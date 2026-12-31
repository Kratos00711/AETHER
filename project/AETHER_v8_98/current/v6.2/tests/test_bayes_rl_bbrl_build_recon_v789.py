import json
from aether_v6.bayes_rl_bbrl_build_recon_v789 import audit_build_system

def test_build_recon_captures_cmake_dependencies_and_ci(tmp_path):
    src=tmp_path/'src'; out=tmp_path/'out'; src.mkdir()
    (src/'CMakeLists.txt').write_text('''# find_package(Fake QUIET)\nfind_package(Boost REQUIRED)\nfind_package(OpenCV REQUIRED)\nadd_subdirectory(src)\ntarget_link_libraries(core PRIVATE Boost::boost)\n''')
    (src/'Makefile').write_text('all:\n\ttrue\n')
    (src/'.gitmodules').write_text('[submodule "x"]\n path = vendor/x\n')
    ci=src/'.github/workflows'; ci.mkdir(parents=True); (ci/'build.yml').write_text('name: build\n')
    r=audit_build_system(src,out)
    assert r['build_system_counts']['cmake']==1
    assert r['build_system_counts']['make']==1
    refs={(x['kind'],x['value']) for x in r['cmake_dependency_and_target_references']}
    assert ('find_package','Boost') in refs and ('find_package','OpenCV') in refs
    assert not any(x['value']=='Fake' for x in r['cmake_dependency_and_target_references'])
    assert r['ci_configuration_files'][0]['path']=='.github/workflows/build.yml'
    assert len(r['git_submodule_metadata'])==1
    loaded=json.loads((out/'AETHER_BBRL_BUILD_RECON_v789.json').read_text())
    assert loaded['interpretation']['compiler_invoked'] is False
    assert (out/'AETHER_BBRL_BUILD_RECON_v789.md').is_file()

def test_missing_build_files_is_valid_empty_inventory(tmp_path):
    src=tmp_path/'src'; src.mkdir(); out=tmp_path/'out'
    r=audit_build_system(src,out)
    assert r['build_file_count']==0
    assert r['cmake_dependency_and_target_references']==[]
