"""Shared footprints, symbols and helpers for the AMC-21-architecture boards."""
FP = dict(
    R="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
    CK="Capacitor_THT:C_Disc_D3.8mm_W2.6mm_P2.50mm",
    CF="Capacitor_THT:C_Rect_L7.2mm_W4.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    CF7="Capacitor_THT:C_Rect_L7.2mm_W7.2mm_P5.00mm_FKS2_FKP2_MKS2_MKP2",
    E5="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", E63="Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", E8="Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",
    LAX="Inductor_THT:L_Axial_L7.0mm_D3.3mm_P10.16mm_Horizontal_Fastron_MICC",
    LT="Inductor_THT:L_Toroid_Vertical_L13.0mm_W6.5mm_P5.60mm",
    T1="amc21:T_Binocular_BN-73-202_4pad",
    D35="Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal", D41="Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",
    LED="LED_THT:LED_D3.0mm",
    QRF="Package_TO_SOT_SMD:SOT-89-3_Handsoldering", Q92="Package_TO_SOT_THT:TO-92_Inline",
    U1="Package_TO_SOT_THT:TO-220-3_Vertical",
    GDT="amc21:GDT_Bourns_2027_Axial_D8.0mm_L6.0mm_P12.70mm_Horizontal",
    PTC="amc21:Fuse_Littelfuse_RXEF_7.4x3.0mm_P5.10mm", COAX="amc21:Pads_CoaxPigtail_RG316",
    PWR="amc21:Pads_PowerWire_1x02_P5.08mm", SW="Button_Switch_THT:SW_CK_JS202011CQN_DPDT_Straight",
    T1L="amc21:T_Binocular_Large_4pad", BNC="amc21:BNC_Amphenol_031-5431-10RFX_Horizontal", RLY="Relay_THT:Relay_DPDT_Kemet_EC2",
    DCJ="amc21:BarrelJack_SameSky_PJ-102AH_Horizontal", LRAD="Inductor_THT:L_Radial_D10.0mm_P5.00mm_Fastron_07M", D15="Diode_THT:D_DO-15_P10.16mm_Horizontal",
    HDR6="Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", HDR10="Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical", CMC="Inductor_THT:L_CommonMode_Toroid_Vertical_L19.3mm_W10.8mm_Px6.35mm_Py15.24mm_Bourns_8100",
    E10="Capacitor_THT:CP_Radial_D10.0mm_P5.00mm", DIP8="Package_DIP:DIP-8_W7.62mm", DIP14="Package_DIP:DIP-14_W7.62mm", R10="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", RV="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical", HDR3="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", HDR2="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", HS="amc21:Heatsink_Fischer_SK104_TO220_in_channel", FN4="amc21:ShieldFence_4x5mm", FN8="amc21:ShieldFence_8x5mm",
    TP="TestPoint:TestPoint_Keystone_5000-5004_Miniature", MH="MountingHole:MountingHole_3.2mm_M3_Pad_Via")
RES = ("Device", "R"); CAP = ("Device", "C"); CPOL = ("Device", "C_Polarized"); IND = ("Device", "L")
DIO = ("Device", "D"); SCH = ("Device", "D_Schottky"); LED = ("Device", "LED")
QRF = ("Device", "Q_NPN_BCE")            # BFQ19S SOT-89: 1 = B, 2 = C (and tab), 3 = E, per the Infineon datasheet
Q92 = ("Transistor_BJT", "2N3904")       # TO-92 EBC, same pinout as the 2N4401
CONN2 = ("Connector_Generic", "Conn_01x02"); COAX = ("Connector", "Conn_Coaxial"); RLY = ("Relay", "EC2-12NU")
BNC_MPN = "Amphenol RF 031-5431-10RFX"; RLY_MPN = "KEMET EC2-12NU (12 V non-latching, 1028 ohm coil)"; TPS = ("Connector", "TestPoint"); MHS = ("Mechanical", "MountingHole_Pad")
def mfr25(v): return f"Yageo MFR-25FBF52-{v}"
BFQ = "Infineon BFQ19SH6327XTSA1"; N4401 = "onsemi 2N4401BU"
QPX = ("Device", "Q_NPN_ECB")            # PXT2222A SOT-89: 1 = E, 2 = C (and tab), 3 = B, per the Nexperia data sheet of 2026-10-20: the mirror image of the BFQ19S
PXT = "Nexperia PXT2222A"

class Design:
    def __init__(self, name, title, comment):
        self.name, self.title, self.comment = name, title, comment
        self.P, self.sections, self.flags, self.notes, self.offboard = [], [], [], "", []
    def section(self, title, ncol=9): self.sections.append([title, ncol, []])
    def add(self, ref, sym, val, fp, pins, mpn, note="", gen=None, dnp=False):
        self.P.append(dict(ref=ref, sym=sym, value=val, fp=fp, pins=pins, mpn=mpn, note=note, gen=gen, dnp=dnp))
        self.sections[-1][2].append(ref)
