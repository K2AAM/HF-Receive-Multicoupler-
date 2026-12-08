"""Shared footprints, symbols and helpers for the AMC-21-architecture boards."""
FP = dict(
    R="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
    CK="Capacitor_THT:C_Disc_D3.8mm_W2.6mm_P2.50mm",
    CF="Capacitor_THT:C_Rect_L7.2mm_W4.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    CF7="Capacitor_THT:C_Rect_L7.2mm_W7.2mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    E5="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", E8="Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",
    LAX="Inductor_THT:L_Axial_L7.0mm_D3.3mm_P10.16mm_Horizontal_Fastron_MICC",
    LT="Inductor_THT:L_Toroid_Vertical_L13.0mm_W6.5mm_P5.60mm",
    T1="amc21:T_Binocular_BN-73-202_4pad (provisional, to be drawn)",
    D35="Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal", D41="Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",
    LED="LED_THT:LED_D3.0mm",
    QRF="Package_TO_SOT_SMD:SOT-89-3_Handsoldering", Q92="Package_TO_SOT_THT:TO-92_Inline",
    U1="Package_TO_SOT_THT:TO-220-3_Vertical",
    GDT="amc21:GDT_Bourns_2027_Axial_D8.0mm_L6.0mm_P12.70mm_Horizontal",
    PTC="amc21:Fuse_Littelfuse_RXEF_7.4x3.0mm_P5.10mm", COAX="amc21:Pads_CoaxPigtail_RG316",
    PWR="amc21:Pads_PowerWire_1x02_P5.08mm", SW="Button_Switch_THT:SW_CK_JS202011CQN_DPDT_Straight",
    TP="TestPoint:TestPoint_Keystone_5000-5004_Miniature", MH="MountingHole:MountingHole_3.2mm_M3_Pad_Via")
RES = ("Device", "R"); CAP = ("Device", "C"); CPOL = ("Device", "C_Polarized"); IND = ("Device", "L")
DIO = ("Device", "D"); SCH = ("Device", "D_Schottky"); LED = ("Device", "LED")
QRF = ("Device", "Q_NPN_BCE")            # BFQ19S SOT-89: 1 = B, 2 = C (and tab), 3 = E. VERIFY against the Infineon datasheet before layout.
Q92 = ("Transistor_BJT", "2N3904")       # TO-92 EBC, same pinout as the 2N4401
CONN2 = ("Connector_Generic", "Conn_01x02"); TPS = ("Connector", "TestPoint"); MHS = ("Mechanical", "MountingHole_Pad")
def mfr25(v): return f"Yageo MFR-25FBF52-{v}"
BFQ = "Infineon BFQ19SH6327XTSA1"; N4401 = "onsemi 2N4401BU"

class Design:
    def __init__(self, name, title, comment):
        self.name, self.title, self.comment = name, title, comment
        self.P, self.sections, self.flags, self.notes = [], [], [], ""
    def section(self, title, ncol=9): self.sections.append([title, ncol, []])
    def add(self, ref, sym, val, fp, pins, mpn, note="", gen=None, dnp=False):
        self.P.append(dict(ref=ref, sym=sym, value=val, fp=fp, pins=pins, mpn=mpn, note=note, gen=gen, dnp=dnp))
        self.sections[-1][2].append(ref)
