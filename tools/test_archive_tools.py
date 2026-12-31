"""Small preservation-tool tests; these do not execute research experiments."""
import hashlib,json,tempfile,unittest
from pathlib import Path
from archive_common import safe_destination,verify_record
from restore_snapshot import restore

class ArchiveToolsTest(unittest.TestCase):
    def test_rejects_traversal_and_windows_absolute_paths(self):
        with tempfile.TemporaryDirectory() as d:
            for bad in ['../escape','/absolute','C:/escape','a/../../escape','a\\..\\escape']:
                with self.subTest(path=bad),self.assertRaises(ValueError):safe_destination(d,bad)

    def test_chunked_bytes_restore_and_corruption_detection(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'repo';root.mkdir();(root/'archive').mkdir()
            (root/'one').write_bytes(b'hello ');(root/'two').write_bytes(b'world')
            data=b'hello world';record={'original_path':'src/example.dat','bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'storage':'chunks','chunks':[{'path':'one'},{'path':'two'}]}
            (root/'archive/FILE_MAP.json').write_text(json.dumps({'member_count':1,'files':[record]}))
            verify_record(record,root)
            out=Path(d)/'restored';restore(out,root)
            self.assertEqual((out/'src/example.dat').read_bytes(),data)
            (root/'two').write_bytes(b'wrong')
            with self.assertRaises(ValueError):verify_record(record,root)

    def test_embedded_git_requires_explicit_opt_in(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'repo';(root/'archive').mkdir(parents=True);(root/'payload').write_bytes(b'metadata')
            record={'original_path':'history/.git/HEAD','bytes':8,'sha256':hashlib.sha256(b'metadata').hexdigest(),'storage':'file','repository_path':'payload'}
            (root/'archive/FILE_MAP.json').write_text(json.dumps({'files':[record]}))
            self.assertEqual(restore(Path(d)/'skip',root),(0,1))
            self.assertEqual(restore(Path(d)/'include',root,True),(1,0))
            self.assertEqual((Path(d)/'include/history/.git/HEAD').read_bytes(),b'metadata')

if __name__=='__main__':unittest.main()
