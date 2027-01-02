"""Corrected positions of traced structures, from the section-correction service (gRPC over TLS).

Measurements (cable length, depth, branch angles) use these positions; ``CORRECTION_MODE_NEIGHBOR`` is the default.
The service answers in volume nanometres; ``corrected_xy_px`` divides by the volume's XY scale so that the positions
replace OData ``VolumeX`` and ``VolumeY``.

Setup: ``pip install grpcio protobuf pandas``, and set ``VIKING_CORRECTIONS_URL`` to the service's ``host:port``.
The generated messages are ``correction_service_pb2.py`` and ``correction_geometry_pb2.py`` in the same folder
(made by ``regenerate_correction_stubs.py``).
"""
from __future__ import annotations

import os

import pandas as pd


#: Seconds to wait for one CorrectStructures answer. Provisional: no measured answer times.
CORRECT_TIMEOUT_SECONDS = 300


def open_stub():
    """The service's ``CorrectStructures`` call; the one place that opens the channel (and would add credentials)."""
    import grpc
    import correction_service_pb2 as pb
    target = os.environ.get("VIKING_CORRECTIONS_URL")
    if not target:
        raise SystemExit("Set VIKING_CORRECTIONS_URL to the correction service's host:port.")
    channel = grpc.secure_channel(target, grpc.ssl_channel_credentials())
    return channel.unary_unary("/Viking.SectionCorrectionServiceTypes.gRPC.V2.AnnotateSectionCorrections/CorrectStructures",
                               request_serializer=pb.CorrectStructuresRequest.SerializeToString,
                               response_deserializer=pb.CorrectStructuresResponse.FromString)


def corrected_locations(structure_ids: list[int], volume: str = "RC1", stos_group: str = "SliceToVolume1",
                        include_children: bool = False, mode: str = "NEIGHBOR") -> tuple[pd.DataFrame, dict]:
    """One row per location: ``ID``, ``StructureID``, ``Z``, ``X_nm``, ``Y_nm``, ``UnresolvedJump``; and the answer's stamp."""
    import correction_service_pb2 as pb
    request = pb.CorrectStructuresRequest(
        set=pb.CorrectionSetId(volume_name=volume, stos_group=stos_group), structure_ids=structure_ids,
        include_children=include_children, correction=getattr(pb, f"CORRECTION_MODE_{mode}"))
    answer = open_stub()(request, timeout=CORRECT_TIMEOUT_SECONDS)
    rows = [(c.location_id, c.structure_id, c.z, c.position.x, c.position.y, c.unresolved_jump)
            for c in answer.locations]
    stamp = answer.stamp if answer.HasField("stamp") else None
    info = ({"service_version": stamp.service_version,
             "field_built_utc": stamp.field_built_utc.ToDatetime().isoformat() + "Z",
             "annotation_fingerprint": stamp.annotation_fingerprint} if stamp else {})
    return pd.DataFrame(rows, columns=["ID", "StructureID", "Z", "X_nm", "Y_nm", "UnresolvedJump"]), info


def corrected_xy_px(frame: pd.DataFrame, structure_ids: list[int], xy_nm: float, **kwargs) -> tuple[pd.DataFrame, dict]:
    """``frame`` (with ``ID``) with ``VolumeX`` and ``VolumeY`` replaced by the corrected positions in pixels.

    A location the service did not return keeps its stored position and ``UnresolvedJump`` is False.
    """
    answer, info = corrected_locations(structure_ids, **kwargs)
    merged = frame.drop(columns=[c for c in ("UnresolvedJump",) if c in frame]).merge(
        answer[["ID", "X_nm", "Y_nm", "UnresolvedJump"]], on="ID", how="left")
    have = merged["X_nm"].notna()
    merged.loc[have, "VolumeX"] = merged.loc[have, "X_nm"] / xy_nm
    merged.loc[have, "VolumeY"] = merged.loc[have, "Y_nm"] / xy_nm
    merged["UnresolvedJump"] = merged["UnresolvedJump"].fillna(False)
    return merged.drop(columns=["X_nm", "Y_nm"]), info


def apply_to_locations(locations: dict[int, dict], structure_ids: list[int], xy_nm: float, **kwargs) -> dict:
    """Move the ``VolumeX`` and ``VolumeY`` of OData location records (``{ID: record}``) to the corrected positions, in place."""
    answer, info = corrected_locations(structure_ids, **kwargs)
    for row in answer.itertuples():
        if row.ID in locations:
            locations[row.ID]["VolumeX"], locations[row.ID]["VolumeY"] = row.X_nm / xy_nm, row.Y_nm / xy_nm
    return info
