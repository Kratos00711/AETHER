"""Native BBRL conformance admission checklist (v8.26)."""
SCHEMA="aether.bbrl.source_conformance.v826"
def checklist():
 return {"schema":SCHEMA,"required_before_native_parity":[
  {"item":"immutable_upstream_commit","evidence_required":"full 40-hex commit SHA from upstream Git history or an authenticated release tag resolved to a commit","status":"BLOCKED"},
  {"item":"source_archive","evidence_required":"archive fetched for the exact immutable commit; record URL, retrieval time, byte count and SHA-256","status":"BLOCKED"},
  {"item":"distribution_fixtures","evidence_required":"native GC/GDL/Grid distribution files and exact serialized theta/reward ordering","status":"NOT_AVAILABLE"},
  {"item":"build_environment","evidence_required":"compiler, standard library, dependencies, build flags and reproducible build log","status":"NOT_RUN"},
  {"item":"native_cli_generation","evidence_required":"native-generated distribution files compared field-by-field against independent reconstruction","status":"NOT_RUN"},
  {"item":"native_algorithm_execution","evidence_required":"native agent execution and result-file parsing on fixed deterministic fixtures","status":"NOT_RUN"},
  {"item":"protocol_statistics","evidence_required":"native exporter output compared against source-literal confidence interval and paired-Z calculations","status":"NOT_RUN"},
  {"item":"cross_source_discrepancy_resolution","evidence_required":"FAQ GC row-5 versus Appendix B GC row-5 resolved against original S2/native fixture","status":"OPEN"}
 ],"prohibited_shortcuts":["mutable branch archive as a substitute for immutable commit","claiming native parity from independent Python reconstruction","rewriting the FAQ transcription to match Appendix B without primary evidence","claiming S2/S3 inspected when only article metadata is available"],"admission":"NO_NATIVE_BUILD_OR_EXECUTION_UNTIL_IMMUTABLE_SOURCE_AND_FIXTURES_ARE_VERIFIED"}
