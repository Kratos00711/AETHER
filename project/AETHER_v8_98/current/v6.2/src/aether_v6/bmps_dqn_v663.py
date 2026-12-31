"""Explicit DQN implementation variant for the Bernoulli metalevel MDP.

The paper reports 5,000,000 DQN training steps but does not specify enough
network/optimizer/replay details in the main text to claim an exact reproduction.
This module therefore exposes all implementation choices in a serializable config.
PyTorch is an optional runtime dependency; importing this module does not require it.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from collections import deque
from typing import Any
import math
import os
import pickle
import tarfile
import tempfile
from pathlib import Path
import numpy as np


@dataclass(frozen=True)
class DQNConfig:
    arms: int = 3
    horizon: int = 25
    hidden_sizes: tuple[int, ...] = (128, 128)
    learning_rate: float = 1e-3
    gamma: float = 1.0
    replay_capacity: int = 100_000
    batch_size: int = 64
    warmup_steps: int = 1_000
    target_update_interval: int = 1_000
    epsilon_start: float = 1.0
    epsilon_end: float = 0.05
    epsilon_decay_steps: int = 1_000_000
    train_steps: int = 5_000_000
    gradient_clip_norm: float = 10.0

    def validate(self) -> "DQNConfig":
        if isinstance(self.arms, bool) or not isinstance(self.arms, int) or self.arms < 2:
            raise ValueError("arms must be an integer >= 2")
        if isinstance(self.horizon, bool) or not isinstance(self.horizon, int) or self.horizon < 2:
            raise ValueError("horizon must be an integer >= 2")
        if not self.hidden_sizes or any(isinstance(x, bool) or not isinstance(x, int) or x < 1 for x in self.hidden_sizes):
            raise ValueError("hidden_sizes must contain positive integers")
        positive_ints = (self.replay_capacity, self.batch_size, self.warmup_steps,
                         self.target_update_interval, self.epsilon_decay_steps, self.train_steps)
        if any(isinstance(x, bool) or not isinstance(x, int) or x < 1 for x in positive_ints):
            raise ValueError("DQN step and buffer settings must be positive integers")
        if self.batch_size > self.replay_capacity:
            raise ValueError("batch_size cannot exceed replay_capacity")
        if not (0 < self.learning_rate < 1) or not math.isfinite(self.learning_rate):
            raise ValueError("learning_rate must be finite and in (0,1)")
        if isinstance(self.gamma, bool) or not (0 <= self.gamma <= 1) or not math.isfinite(self.gamma):
            raise ValueError("gamma must be finite and in [0,1]")
        if any(isinstance(x, bool) or not math.isfinite(x) for x in
               (self.epsilon_start, self.epsilon_end)) or not (0 <= self.epsilon_end <= self.epsilon_start <= 1):
            raise ValueError("epsilon schedule must satisfy 0 <= end <= start <= 1")
        if isinstance(self.gradient_clip_norm, bool) or not math.isfinite(self.gradient_clip_norm) or self.gradient_clip_norm <= 0:
            raise ValueError("gradient_clip_norm must be finite and positive")
        return self

    def as_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["hidden_sizes"] = list(self.hidden_sizes)
        return d


def encode_belief(alpha, beta, remaining_computations: int, horizon: int) -> np.ndarray:
    """Fixed-width normalized state: alpha/h, beta/h for each arm, remaining/h."""
    a = np.asarray(alpha, dtype=np.float32)
    b = np.asarray(beta, dtype=np.float32)
    if a.ndim != 1 or a.size == 0 or b.shape != a.shape:
        raise ValueError("alpha and beta must be matching nonempty vectors")
    if not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)) or np.any(a <= 0) or np.any(b <= 0):
        raise ValueError("Beta parameters must be finite and positive")
    if isinstance(horizon, bool) or not isinstance(horizon, (int, np.integer)) or horizon < 2:
        raise ValueError("horizon must be an integer >= 2")
    if isinstance(remaining_computations, bool) or not isinstance(remaining_computations, (int, np.integer)) or not 0 <= remaining_computations <= horizon - 1:
        raise ValueError("remaining_computations must be in [0, horizon-1]")
    return np.concatenate((a / float(horizon), b / float(horizon),
                           np.asarray([remaining_computations / float(horizon)], dtype=np.float32)))


class _Replay:
    def __init__(self, capacity: int, state_dim: int, rng: np.random.Generator):
        self.capacity = capacity
        self.rng = rng
        self.s = np.zeros((capacity, state_dim), dtype=np.float32)
        self.a = np.zeros(capacity, dtype=np.int64)
        self.r = np.zeros(capacity, dtype=np.float32)
        self.ns = np.zeros((capacity, state_dim), dtype=np.float32)
        self.done = np.ones(capacity, dtype=np.float32)
        self.n = 0
        self.pos = 0

    def add(self, s, a, r, ns, done):
        i = self.pos
        self.s[i] = s; self.a[i] = a; self.r[i] = r
        self.ns[i] = ns; self.done[i] = float(done)
        self.pos = (self.pos + 1) % self.capacity
        self.n = min(self.n + 1, self.capacity)

    def sample(self, batch_size):
        ix = self.rng.integers(0, self.n, size=batch_size)
        return self.s[ix], self.a[ix], self.r[ix], self.ns[ix], self.done[ix]


class BernoulliMetaDQN:
    """Vanilla replay-based DQN for the paper's independent Beta-arm meta-MDP.

    Actions 0..k-1 compute on an arm; action k terminates. The terminal
    action returns max posterior mean. Computation transitions earn -cost and
    draw their Bernoulli observation from the current posterior predictive.
    """
    def __init__(self, config: DQNConfig, *, seed: int = 0, device: str = "cpu"):
        self.config = config.validate()
        if isinstance(seed, bool) or not isinstance(seed, (int, np.integer)) or seed < 0:
            raise ValueError("seed must be a non-negative integer")
        try:
            import torch
            from torch import nn
        except ImportError as exc:
            raise ImportError("PyTorch is required to train/evaluate the DQN baseline") from exc
        self.torch = torch
        self.device = torch.device(device)
        self.seed = int(seed)
        self.rng = np.random.default_rng(self.seed)
        self.action_count = self.config.arms + 1
        state_dim = 2 * self.config.arms + 1

        def build_network():
            layers: list[Any] = []
            in_dim = state_dim
            for width in self.config.hidden_sizes:
                layers.extend((nn.Linear(in_dim, width), nn.ReLU()))
                in_dim = width
            layers.append(nn.Linear(in_dim, self.action_count))
            return nn.Sequential(*layers)

        # Isolate initialization from the caller's global CPU RNG state.
        # This avoids silently perturbing unrelated PyTorch code in-process.
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(self.seed)
            self.online = build_network().to(self.device)
            self.target = build_network().to(self.device)
        self.target.load_state_dict(self.online.state_dict())
        self.target.eval()
        self.optimizer = torch.optim.Adam(self.online.parameters(), lr=self.config.learning_rate)
        self.replay = _Replay(self.config.replay_capacity, state_dim, self.rng)
        self.gradient_steps = 0
        self.training_steps = 0
        self.loss_history: list[float] = []
        # Persist the in-flight metalevel episode so chunked training is
        # exactly resumable rather than silently restarting at each call.
        self._episode_alpha = np.ones(self.config.arms, dtype=np.float64)
        self._episode_beta = np.ones(self.config.arms, dtype=np.float64)
        self._episode_remaining = self.config.horizon - 1
        self._episode_return = 0.0
        self._active_cost: float | None = None
        self.episodes_completed_total = 0

    def _valid_actions(self, remaining: int) -> np.ndarray:
        # STOP is always valid; computations are valid only with budget remaining.
        return np.arange(self.action_count, dtype=np.int64) if remaining > 0 else np.asarray([self.config.arms], dtype=np.int64)

    def _epsilon(self, step: int) -> float:
        frac = min(1.0, step / self.config.epsilon_decay_steps)
        return self.config.epsilon_start + frac * (self.config.epsilon_end - self.config.epsilon_start)

    def _q_values(self, state: np.ndarray) -> np.ndarray:
        with self.torch.no_grad():
            x = self.torch.as_tensor(state, dtype=self.torch.float32, device=self.device).unsqueeze(0)
            return self.online(x).squeeze(0).cpu().numpy()

    def act(self, alpha, beta, remaining_computations: int, *, greedy: bool = True) -> int:
        state = encode_belief(alpha, beta, remaining_computations, self.config.horizon)
        valid = self._valid_actions(int(remaining_computations))
        if not greedy and self.rng.random() < self._epsilon(self.training_steps):
            return int(self.rng.choice(valid))
        q = self._q_values(state)
        return int(valid[np.argmax(q[valid])])

    def _train_batch(self) -> float:
        torch = self.torch
        s, a, r, ns, done = self.replay.sample(self.config.batch_size)
        st = torch.as_tensor(s, device=self.device)
        at = torch.as_tensor(a, device=self.device).long().unsqueeze(1)
        rt = torch.as_tensor(r, device=self.device)
        nst = torch.as_tensor(ns, device=self.device)
        dt = torch.as_tensor(done, device=self.device)
        q = self.online(st).gather(1, at).squeeze(1)
        with torch.no_grad():
            next_values = self.target(nst)
            # At zero remaining computations, STOP is the only legal action.
            exhausted = nst[:, -1] <= 0.0
            if exhausted.any():
                next_values[exhausted, :self.config.arms] = -torch.inf
            next_q = next_values.max(dim=1).values
            target = rt + self.config.gamma * (1.0 - dt) * next_q
        loss = torch.nn.functional.smooth_l1_loss(q, target)
        self.optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.online.parameters(), self.config.gradient_clip_norm)
        self.optimizer.step()
        self.gradient_steps += 1
        return float(loss.detach().cpu())

    def train(self, *, cost: float, steps: int | None = None) -> dict[str, Any]:
        if isinstance(cost, (bool, np.bool_)) or not math.isfinite(float(cost)) or float(cost) < 0:
            raise ValueError("cost must be finite and non-negative")
        cost = float(cost)
        total_steps = self.config.train_steps if steps is None else steps
        if isinstance(total_steps, bool) or not isinstance(total_steps, int) or total_steps < 1:
            raise ValueError("steps must be a positive integer")
        if self._active_cost is not None and not math.isclose(cost, self._active_cost, rel_tol=0.0, abs_tol=0.0):
            raise ValueError("cannot change cost while a training episode is in progress")
        self._active_cost = cost
        start_total_steps = self.training_steps
        start_episodes = self.episodes_completed_total
        recent_returns: deque[float] = deque(maxlen=100)
        for _ in range(int(total_steps)):
            if self._active_cost is None:
                self._active_cost = cost
            a, b, remaining = self._episode_alpha, self._episode_beta, self._episode_remaining
            state = encode_belief(a, b, remaining, self.config.horizon)
            eps = self._epsilon(self.training_steps)
            valid = self._valid_actions(remaining)
            if self.rng.random() < eps:
                action = int(self.rng.choice(valid))
            else:
                q = self._q_values(state)
                action = int(valid[np.argmax(q[valid])])
            if action == self.config.arms:
                reward = float(np.max(a / (a + b)))
                next_state = state.copy()
                done = True
            else:
                p = float(a[action] / (a[action] + b[action]))
                success = self.rng.random() < p
                if success:
                    a[action] += 1.0
                else:
                    b[action] += 1.0
                reward = -cost
                remaining -= 1
                next_state = encode_belief(a, b, remaining, self.config.horizon)
                done = False
            self.replay.add(state, action, reward, next_state, done)
            self._episode_return += reward
            self.training_steps += 1
            if self.replay.n >= max(self.config.batch_size, self.config.warmup_steps):
                loss = self._train_batch()
                if self.training_steps % 1000 == 0:
                    self.loss_history.append(loss)
            if self.training_steps % self.config.target_update_interval == 0:
                self.target.load_state_dict(self.online.state_dict())
            if done:
                recent_returns.append(self._episode_return)
                self.episodes_completed_total += 1
                self._episode_alpha = np.ones(self.config.arms, dtype=np.float64)
                self._episode_beta = np.ones(self.config.arms, dtype=np.float64)
                self._episode_remaining = self.config.horizon - 1
                self._episode_return = 0.0
                self._active_cost = None
        return {
            "algorithm": "vanilla_dqn_bernoulli_metalevel_v663",
            "config": self.config.as_dict(),
            "cost": cost,
            "steps_executed": self.training_steps - start_total_steps,
            "training_steps_total": self.training_steps,
            "episodes_completed": self.episodes_completed_total - start_episodes,
            "episodes_completed_total": self.episodes_completed_total,
            "recent_training_return_mean": float(np.mean(recent_returns)) if recent_returns else None,
            "gradient_steps": self.gradient_steps,
            "loss_checkpoints": list(self.loss_history),
            "episode_in_progress": self._episode_remaining < self.config.horizon - 1,
            "source_fidelity": "paper reports 5,000,000 steps; network/replay/optimizer details here are explicit implementation choices, not verified author settings",
        }

    def evaluate(self, *, cost: float, episodes: int = 1000, seed: int = 1) -> dict[str, Any]:
        if isinstance(cost, (bool, np.bool_)) or not math.isfinite(float(cost)) or float(cost) < 0:
            raise ValueError("cost must be finite and non-negative")
        if isinstance(episodes, (bool, np.bool_)) or not isinstance(episodes, (int, np.integer)) or episodes < 1:
            raise ValueError("episodes must be a positive integer")
        if isinstance(seed, (bool, np.bool_)) or not isinstance(seed, (int, np.integer)) or seed < 0:
            raise ValueError("seed must be a non-negative integer")
        rng = np.random.default_rng(int(seed))
        # `returns` is retained as a backwards-compatible alias for the
        # latent selected-arm mean minus costs. The paper's variance-reduced
        # metalevel score is max posterior mean minus costs; record it
        # separately as the primary source-aligned evaluation quantity.
        latent_returns = np.empty(episodes, dtype=np.float64)
        metalevel_returns = np.empty(episodes, dtype=np.float64)
        computations = np.empty(episodes, dtype=np.int64)
        for ep in range(episodes):
            theta = rng.beta(1.0, 1.0, size=self.config.arms)
            a = np.ones(self.config.arms, dtype=np.float64)
            b = np.ones(self.config.arms, dtype=np.float64)
            spent = 0.0
            n = 0
            while n < self.config.horizon - 1:
                action = self.act(a, b, self.config.horizon - 1 - n, greedy=True)
                if action == self.config.arms:
                    break
                success = rng.random() < theta[action]
                if success:
                    a[action] += 1.0
                else:
                    b[action] += 1.0
                spent += float(cost)
                n += 1
            posterior_means = a / (a + b)
            chosen = int(np.argmax(posterior_means))
            latent_returns[ep] = float(theta[chosen] - spent)
            metalevel_returns[ep] = float(np.max(posterior_means) - spent)
            computations[ep] = n
        return {
            "episodes": episodes,
            # Backward-compatible legacy fields: latent selected-arm value.
            "mean_return": float(latent_returns.mean()),
            "sd_return": float(latent_returns.std(ddof=1)) if episodes > 1 else 0.0,
            "se_return": float(latent_returns.std(ddof=1) / np.sqrt(episodes)) if episodes > 1 else 0.0,
            "returns": latent_returns.tolist(),
            "latent_selected_arm_mean_minus_cost": latent_returns.tolist(),
            # Source-aligned metalevel reward: expected external reward under
            # the current posterior, less the accumulated computation costs.
            "mean_metalevel_return": float(metalevel_returns.mean()),
            "sd_metalevel_return": float(metalevel_returns.std(ddof=1)) if episodes > 1 else 0.0,
            "se_metalevel_return": float(metalevel_returns.std(ddof=1) / np.sqrt(episodes)) if episodes > 1 else 0.0,
            "metalevel_returns": metalevel_returns.tolist(),
            "mean_computations": float(computations.mean()),
            "computations": computations.tolist(),
            "evaluation_score_definition": "max_posterior_mean_minus_accumulated_computation_cost",
        }

    def checkpoint(self) -> dict[str, Any]:
        """Return a complete in-memory training checkpoint (not weights only)."""
        return {
            "schema_version": 2,
            "algorithm": "vanilla_dqn_bernoulli_metalevel_v663",
            "config": self.config.as_dict(),
            "seed": self.seed,
            "training_steps": self.training_steps,
            "gradient_steps": self.gradient_steps,
            "episodes_completed_total": self.episodes_completed_total,
            "online_state_dict": {k: v.detach().cpu().clone() for k, v in self.online.state_dict().items()},
            "target_state_dict": {k: v.detach().cpu().clone() for k, v in self.target.state_dict().items()},
            "optimizer_state_dict": self.optimizer.state_dict(),
            "replay": {"s": self.replay.s.copy(), "a": self.replay.a.copy(),
                       "r": self.replay.r.copy(), "ns": self.replay.ns.copy(),
                       "done": self.replay.done.copy(), "n": self.replay.n, "pos": self.replay.pos},
            "numpy_rng_state": self.rng.bit_generator.state,
            "episode": {"alpha": self._episode_alpha.copy(), "beta": self._episode_beta.copy(),
                        "remaining": self._episode_remaining, "return": self._episode_return,
                        "active_cost": self._active_cost},
            "loss_history": list(self.loss_history),
        }

    def save_checkpoint(self, path: str | os.PathLike) -> Path:
        """Atomically persist a complete checkpoint to a trusted local file.

        The temporary file is created beside the destination so os.replace is
        atomic on the same filesystem. The containing directory is fsynced on
        POSIX where supported. Checkpoints use PyTorch serialization and must
        only be loaded from trusted sources (pickle-based format).
        """
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.", suffix=".tmp", dir=str(destination.parent)
        )
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as handle:
                self.torch.save(self.checkpoint(), handle)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, destination)
            if os.name == "posix":
                try:
                    directory_fd = os.open(destination.parent, os.O_RDONLY)
                    try:
                        os.fsync(directory_fd)
                    finally:
                        os.close(directory_fd)
                except OSError:
                    # Some filesystems do not support directory fsync. The
                    # atomic rename still protects against partial file writes.
                    pass
        except BaseException:
            try:
                temporary.unlink(missing_ok=True)
            finally:
                raise
        return destination

    def load_checkpoint_file(self, path: str | os.PathLike) -> None:
        """Restore a checkpoint saved by :meth:`save_checkpoint`.

        Only load files created by a trusted process: torch.load uses pickle
        semantics for optimizer and NumPy RNG state and is unsafe for untrusted
        input. map_location keeps tensor storage compatible with this agent's
        configured device.
        """
        source = Path(path)
        if not source.is_file():
            raise FileNotFoundError(source)
        try:
            checkpoint = self.torch.load(
                source, map_location=self.device, weights_only=False
            )
        except (OSError, RuntimeError, EOFError, ValueError, TypeError, pickle.UnpicklingError, tarfile.TarError, IndexError) as exc:
            raise ValueError("DQN checkpoint file is unreadable or corrupt") from exc
        self.load_checkpoint(checkpoint)

    def load_checkpoint(self, checkpoint: dict[str, Any]) -> None:
        """Restore all training state; reject incompatible or malformed checkpoints."""
        if not isinstance(checkpoint, dict) or checkpoint.get("schema_version") != 2:
            raise ValueError("unsupported or malformed DQN checkpoint schema")
        if checkpoint.get("algorithm") != "vanilla_dqn_bernoulli_metalevel_v663":
            raise ValueError("DQN checkpoint algorithm mismatch")
        if checkpoint.get("config") != self.config.as_dict() or checkpoint.get("seed") != self.seed:
            raise ValueError("DQN checkpoint config/seed mismatch")
        replay = checkpoint.get("replay")
        episode = checkpoint.get("episode")
        required_replay = {"s", "a", "r", "ns", "done", "n", "pos"}
        if not isinstance(replay, dict) or set(replay) != required_replay or not isinstance(episode, dict):
            raise ValueError("DQN checkpoint replay/episode state is malformed")
        arrays = {name: np.asarray(replay[name]) for name in ("s", "a", "r", "ns", "done")}
        expected = {"s": self.replay.s.shape, "a": self.replay.a.shape, "r": self.replay.r.shape,
                    "ns": self.replay.ns.shape, "done": self.replay.done.shape}
        if any(arrays[k].shape != expected[k] for k in expected):
            raise ValueError("DQN checkpoint replay buffer shape mismatch")
        n, pos = replay["n"], replay["pos"]
        if any(isinstance(x, bool) or not isinstance(x, int) for x in (n, pos)) or not (0 <= n <= self.replay.capacity) or not (0 <= pos < self.replay.capacity):
            raise ValueError("DQN checkpoint replay cursor is invalid")
        if n < self.replay.capacity and pos != n:
            raise ValueError("DQN checkpoint replay cursor is inconsistent with buffer occupancy")
        if (not np.all(np.isfinite(arrays["s"])) or not np.all(np.isfinite(arrays["ns"])) or
                not np.all(np.isfinite(arrays["r"])) or not np.all(np.isfinite(arrays["done"])) or
                np.any((arrays["done"] != 0) & (arrays["done"] != 1)) or
                np.any(arrays["a"] < 0) or np.any(arrays["a"] >= self.action_count)):
            raise ValueError("DQN checkpoint replay contents are invalid")
        counters = (checkpoint.get("training_steps"), checkpoint.get("gradient_steps"),
                    checkpoint.get("episodes_completed_total"))
        if any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in counters):
            raise ValueError("DQN checkpoint counters are invalid")
        alpha = np.asarray(episode.get("alpha"), dtype=np.float64)
        beta = np.asarray(episode.get("beta"), dtype=np.float64)
        remaining = episode.get("remaining")
        episode_return = episode.get("return")
        if alpha.shape != (self.config.arms,) or beta.shape != (self.config.arms,) or not np.all(np.isfinite(alpha)) or not np.all(np.isfinite(beta)) or np.any(alpha <= 0) or np.any(beta <= 0):
            raise ValueError("DQN checkpoint in-flight belief state is invalid")
        if isinstance(remaining, bool) or not isinstance(remaining, int) or not 0 <= remaining <= self.config.horizon - 1:
            raise ValueError("DQN checkpoint remaining budget is invalid")
        if not isinstance(episode_return, (int, float)) or not math.isfinite(episode_return):
            raise ValueError("DQN checkpoint in-flight return is invalid")
        active_cost = episode.get("active_cost")
        if active_cost is not None and (isinstance(active_cost, bool) or not isinstance(active_cost, (int, float)) or not math.isfinite(active_cost) or active_cost < 0):
            raise ValueError("DQN checkpoint active cost is invalid")
        loss_history = checkpoint.get("loss_history", [])
        if not isinstance(loss_history, list) or any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) for x in loss_history):
            raise ValueError("DQN checkpoint loss history is invalid")
        try:
            self.online.load_state_dict(checkpoint["online_state_dict"])
            self.target.load_state_dict(checkpoint["target_state_dict"])
            self.optimizer.load_state_dict(checkpoint["optimizer_state_dict"])
            self.rng.bit_generator.state = checkpoint["numpy_rng_state"]
        except (KeyError, TypeError, ValueError, RuntimeError) as exc:
            raise ValueError("DQN checkpoint model/optimizer/RNG state is invalid") from exc
        for name, array in arrays.items():
            getattr(self.replay, name)[:] = array
        self.replay.n, self.replay.pos = n, pos
        self.training_steps = counters[0]
        self.gradient_steps = counters[1]
        self.episodes_completed_total = counters[2]
        self._episode_alpha, self._episode_beta = alpha.copy(), beta.copy()
        self._episode_remaining = remaining
        self._episode_return = float(episode_return)
        self._active_cost = active_cost
        self.loss_history = list(loss_history)


def train_dqn_baseline(*, arms: int, cost: float, seed: int, config: DQNConfig | None = None,
                       steps: int | None = None, device: str = "cpu") -> tuple[BernoulliMetaDQN, dict[str, Any]]:
    cfg = config or DQNConfig(arms=arms)
    if cfg.arms != arms:
        raise ValueError("config.arms must match arms")
    agent = BernoulliMetaDQN(cfg, seed=seed, device=device)
    summary = agent.train(cost=cost, steps=steps)
    return agent, summary
