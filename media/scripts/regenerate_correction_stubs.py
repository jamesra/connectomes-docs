"""Regenerate correction_service_pb2.py and correction_geometry_pb2.py from Viking's protos (needs grpcio-tools;
readers do not run this).

Built from the gRPC_Protos commit db6b7aa (SectionCorrection/section_correction_v2.proto, Common/geometry.proto).
Run: python regenerate_correction_stubs.py <path to Viking>/gRPC_Protos
Fields are only ever added with new numbers, so older stubs keep working against a newer service; regenerate when a
script needs a new field.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

proto, here = Path(sys.argv[1]), Path(__file__).parent
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([sys.executable, "-m", "grpc_tools.protoc", "-I", str(proto), f"--python_out={tmp}",
                    "SectionCorrection/section_correction_v2.proto", "Common/geometry.proto"], check=True)
    geometry = (Path(tmp) / "Common" / "geometry_pb2.py").read_text(encoding="utf-8")
    service = (Path(tmp) / "SectionCorrection" / "section_correction_v2_pb2.py").read_text(encoding="utf-8")
    service = service.replace("from Common import geometry_pb2 as", "import correction_geometry_pb2 as")
    (here / "correction_geometry_pb2.py").write_text(geometry, encoding="utf-8", newline="\n")
    (here / "correction_service_pb2.py").write_text(service, encoding="utf-8", newline="\n")
