"""连接器识别：真实工程里的写法很杂，这里把已知样本钉住。"""

from __future__ import annotations

import pytest

from matecheck.analyze import Component, is_connector


def comp(designator: str, device: str, *, attrs: dict | None = None) -> Component:
    return Component(
        designator=designator,
        device=device,
        footprint="",
        doc_uuid="d",
        element_id="e",
        attrs=attrs or {},
    )


@pytest.mark.parametrize(
    "designator,device",
    [
        ("J1", "USB_C"),
        ("J2", "HDR_2P"),
        ("J_BAT", "2.54mm 1*2P"),
        ("J1", "Micro-USB"),
        ("J2", "UART1_HDR"),
        ("J1", "TYPE-C 16PIN 2MD(073)"),
        ("CN1", "PZ254V-11-03P"),
        ("U16", "XH2.54_4P_直插"),
        ("U7", "WAFER-GH1.25-4PWB"),
    ],
)
def test_connector_recognised(designator: str, device: str) -> None:
    assert is_connector(comp(designator, device))


@pytest.mark.parametrize(
    "designator,device",
    [
        ("U1", "CH32V203C8T6"),          # MCU 不能因为描述里带 USB 就算连接器
        ("U3", "AMS1117-3.3"),
        ("R1", "0402WGF5101TCE"),
        ("U1", "USB_HUB_IC"),            # 名字带 USB 但位号不是连接器位号
        ("L1", "FXL0630-4R7-M"),         # 电感
        ("Q21", "TPH1R403NL_1"),         # MOSFET（名字里有 PH1，但不是 XH2.54 这种系列）
        ("U3", "ANT-F-1-2.4G-1.6mmFR4-WCH"),  # 天线，名字里有 1.6mm
    ],
)
def test_not_connector(designator: str, device: str) -> None:
    assert not is_connector(comp(designator, device))


def test_attr_type_wins_over_name() -> None:
    """属性里明确是排针时，即使器件名不像也要认。"""
    c = comp("X9", "任意名字", attrs={"Type": "排针", "LCSC Part Name": "排针 2.54"})
    assert is_connector(c)
