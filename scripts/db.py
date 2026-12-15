import psycopg2
import os

csv_dir = './output'

class MIPOV2025DB:

    path = "../output/MIPOV2025.db"

    table_templates = {
        "dienstregeling":"""
CREATE TABLE IF NOT EXISTS mipov.drg (
    Concessiegebied       VARCHAR(100)   NOT NULL,
    Concessieverlener     VARCHAR(100)   NOT NULL,
    Concessiehouder       VARCHAR(100)   NOT NULL,
    Concessiedeel         VARCHAR(100)   NOT NULL,
    Concessiedatum        DATE           NOT NULL,
    Bestandsdatum         DATE           NOT NULL,
    Datum                 DATE           NOT NULL,
    LijnNummer            VARCHAR(50)    NOT NULL,
    LijnRichting          VARCHAR(20)    NOT NULL,
    LijnType              VARCHAR(40)    NOT NULL,
    Modaliteit            VARCHAR(10)    NOT NULL,
    EersteRit             TIME(0)        NOT NULL,
    "EersteRit-DagOffset"   INT            NOT NULL,
    LaatsteRit            TIME(0)        NOT NULL,
    "LaatsteRit-DagOffset"  INT            NOT NULL,
    AantalPlan            INT            NOT NULL,
    CapTotPlan            INT            NOT NULL,
    CapZitPlan            INT            NOT NULL,
    CapFietsPlan          INT            NOT NULL,
    CapAutoPlan           INT            NOT NULL,
    DrkPlan               DECIMAL(18,3)  NOT NULL,
    DruPlan               VARCHAR(30)    NOT NULL,
    AantalPubl            INT            NOT NULL,
    CapTotPubl            INT            NOT NULL,
    CapZitPubl            INT            NOT NULL,
    CapFietsPubl          INT            NOT NULL,
    CapAutoPubl           INT            NOT NULL,
    DrkPubl               DECIMAL(18,3)  NOT NULL,
    DruPubl               VARCHAR(30)    NOT NULL,
    CONSTRAINT pk_drg PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, Datum, LijnNummer, LijnRichting,
        LijnType, Modaliteit
    )
);
        """,
        "voer_en_vaartuigen":"""
        CREATE TABLE IF NOT EXISTS mipov.vtg (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    Bouwjaar           DATE          NOT NULL,
    Kenteken           VARCHAR(20)   NULL,
    Nummer             VARCHAR(50)   NOT NULL,
    Brandstof          VARCHAR(20)   NOT NULL,
    Emissie            VARCHAR(50)   NOT NULL,
    Eigendom           VARCHAR(20)   NOT NULL,
    Toegankelijkheid   VARCHAR(10)   NOT NULL,
    Merk               VARCHAR(100)  NOT NULL,
    Model              VARCHAR(100)  NOT NULL,
    Type               VARCHAR(100)  NOT NULL,
    Huisstijl          VARCHAR(100)  NOT NULL,
    Aandrijving        VARCHAR(100)  NULL,
    Entertainment      VARCHAR(100)  NULL,
    Catering           VARCHAR(100)  NULL,
    CapZit             INT           NOT NULL,
    CapSta             INT           NOT NULL,
    CapRol             INT           NOT NULL,
    CapFiets           INT           NOT NULL,
    CapAuto            INT           NOT NULL,
    CONSTRAINT pk_vtg PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Modaliteit, Bouwjaar,
        Nummer
    )
);
        """,
        "volledig_gerealiseerde_ritten":"""
        CREATE TABLE IF NOT EXISTS mipov.vgr (
    Concessiegebied    VARCHAR(100)   NOT NULL,
    Concessieverlener  VARCHAR(100)   NOT NULL,
    Concessiehouder    VARCHAR(100)   NOT NULL,
    Concessiedeel      VARCHAR(100)   NOT NULL,
    Concessiedatum     DATE           NOT NULL,
    Bestandsdatum      DATE           NOT NULL,
    Datum              DATE           NOT NULL,
    LijnNummer         VARCHAR(50)    NOT NULL,
    LijnRichting       VARCHAR(20)    NOT NULL,
    LijnType           VARCHAR(40)    NOT NULL,
    Modaliteit         VARCHAR(10)    NOT NULL,
    RitAantal          INT            NOT NULL,
    RitDru             VARCHAR(30)    NOT NULL,
    RitDrk             DECIMAL(18,3)  NOT NULL,
    CONSTRAINT pk_vgr PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, Datum, LijnNummer, LijnRichting,
        LijnType, Modaliteit
    )
);
        """,
        "niet_volledig_gerealiseerde_ritten":"""
        CREATE TABLE IF NOT EXISTS mipov.nvg (
    Concessiegebied    VARCHAR(100)   NOT NULL,
    Concessieverlener  VARCHAR(100)   NOT NULL,
    Concessiehouder    VARCHAR(100)   NOT NULL,
    Concessiedeel      VARCHAR(100)   NOT NULL,
    Concessiedatum     DATE           NOT NULL,
    Bestandsdatum      DATE           NOT NULL,
    Datum              DATE           NOT NULL,
    LijnNummer         VARCHAR(50)    NOT NULL,
    LijnRichting       VARCHAR(20)    NOT NULL,
    Modaliteit         VARCHAR(10)    NOT NULL,
    RitNummer          INT            NOT NULL,
    Uitvalcode         VARCHAR(10)    NOT NULL,
    DruUitval          VARCHAR(30)    NOT NULL,
    DrkUitval          DECIMAL(18,3)  NOT NULL,
    PercDru            DECIMAL(18,3)  NOT NULL,
    PercDrk            DECIMAL(18,3)  NOT NULL,
    CONSTRAINT pk_nvg PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, Datum, LijnNummer, LijnRichting,
        Modaliteit, RitNummer, Uitvalcode
    )
);
        """,
        "punctualiteit":"""
        CREATE TABLE IF NOT EXISTS mipov.vap (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    Dagsoort           VARCHAR(20)   NOT NULL,
    LijnNummer         VARCHAR(50)   NOT NULL,
    LijnRichting       VARCHAR(20)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    Haltetype          VARCHAR(10)   NOT NULL,
    Haltecode          VARCHAR(50)   NOT NULL,
    Punctype           VARCHAR(10)   NOT NULL,
    AantalRitten       INT           NOT NULL,
    Voor121plus        INT           NOT NULL,
    "Voor61-120"         INT           NOT NULL,
    "Voor46-60"          INT           NOT NULL,
    "Voor31-45"          INT           NOT NULL,
    "Voor16-30"          INT           NOT NULL,
    "Voor1-15"           INT           NOT NULL,
    "Na0-15"             INT           NOT NULL,
    "Na16-30"            INT           NOT NULL,
    "Na31-60"            INT           NOT NULL,
    "Na61-90"            INT           NOT NULL,
    "Na91-120"           INT           NOT NULL,
    "Na121-150"          INT           NOT NULL,
    "Na151-180"          INT           NOT NULL,
    "Na181-300"          INT           NOT NULL,
    "Na301-600"          INT           NOT NULL,
    "Na601-900"          INT           NOT NULL,
    Na901plus          INT           NOT NULL,
    Onbekend           INT           NOT NULL,
    CONSTRAINT pk_vap PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Dagsoort, LijnNummer,
        LijnRichting, Modaliteit, Haltetype, Haltecode, Punctype
    )
);
        """,
        "aansluitingen":"""
        CREATE TABLE IF NOT EXISTS mipov.asl (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    HalteVan           VARCHAR(50)   NOT NULL,
    LijnVan            VARCHAR(50)   NOT NULL,
    HalteNaar          VARCHAR(50)   NOT NULL,
    LijnNaar           VARCHAR(50)   NOT NULL,
    AantalAansluit     INT           NOT NULL,
    AantalWelGeh       INT           NOT NULL,
    AantalNietGeh      INT           NOT NULL,
    AantalOnbekend     INT           NOT NULL,
    CONSTRAINT pk_asl PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, HalteVan, LijnVan,
        HalteNaar, LijnNaar
    )
);
        """,
        "in_en_uitstappers":"""
        CREATE TABLE IF NOT EXISTS mipov.ius (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    Dagsoort           VARCHAR(20)   NOT NULL,
    Uurblok            VARCHAR(50)   NOT NULL,
    Haltecode          VARCHAR(50)   NOT NULL,
    LijnNummer         VARCHAR(50)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    AantalIn           INT           NOT NULL,
    AantalUit          INT           NOT NULL,
    CONSTRAINT pk_ius PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Dagsoort, Uurblok,
        Haltecode, LijnNummer, Modaliteit
    )
);
        """,
        "overstappers":"""
        CREATE TABLE IF NOT EXISTS mipov.ovs (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          DATE          NOT NULL,
    Dagsoort           VARCHAR(20)   NOT NULL,
    HalteVan           VARCHAR(50)   NOT NULL,
    LijnVan            VARCHAR(50)   NOT NULL,
    HalteNaar          VARCHAR(50)   NOT NULL,
    LijnNaar           VARCHAR(50)   NOT NULL,
    AantalOver         INT           NOT NULL,
    CONSTRAINT pk_ovs PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Dagsoort, HalteVan,
        LijnVan, HalteNaar, LijnNaar
    )
);
        """,
        "ritten":"""
CREATE TABLE IF NOT EXISTS mipov.rit (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          DATE          NOT NULL,
    Dagsoort           VARCHAR(20)   NOT NULL,
    LijnNummer         VARCHAR(50)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    RitVan             VARCHAR(50)   NOT NULL,
    RitNaar            VARCHAR(50)   NOT NULL,
    RitAfstand         INT           NOT NULL,
    RitAantal          INT           NOT NULL,
    DuurTot            VARCHAR(30)   NOT NULL,
    DuurMin            VARCHAR(30)   NOT NULL,
    DuurMax            VARCHAR(30)   NOT NULL,
    Spreiding          VARCHAR(30)   NOT NULL,
    CONSTRAINT pk_rit PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Dagsoort, LijnNummer,
        Modaliteit, RitVan, RitNaar, RitAfstand
    )
);
        """,
        "rit":"""
        CREATE TABLE IF NOT EXISTS mipov.bez (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    Dagsoort           VARCHAR(20)   NOT NULL,
    LijnNummer         VARCHAR(50)   NOT NULL,
    LijnRichting       VARCHAR(20)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    Uurblok            VARCHAR(50)   NOT NULL,
    Haltecode          VARCHAR(50)   NOT NULL,
    Volgnummer         INT           NOT NULL,
    Afstand            INT           NOT NULL,
    RitAantal          INT           NOT NULL,
    Bezetting          INT           NOT NULL,
    MinBezet           INT           NOT NULL,
    MaxBezet           INT           NOT NULL,
    Percentiel15       INT           NOT NULL,
    Percentiel85       INT           NOT NULL,
    CONSTRAINT pk_bez PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Dagsoort, LijnNummer,
        LijnRichting, Modaliteit, Uurblok, Haltecode, Volgnummer, Afstand
    )
);
        """,
        "reizen":"""
        CREATE TABLE IF NOT EXISTS mipov.rei (
    Concessiegebied    VARCHAR(100)   NOT NULL,
    Concessieverlener  VARCHAR(100)   NOT NULL,
    Concessiehouder    VARCHAR(100)   NOT NULL,
    Concessiedeel      VARCHAR(100)   NOT NULL,
    Concessiedatum     DATE           NOT NULL,
    Bestandsdatum      DATE           NOT NULL,
    JaarMaand          VARCHAR(10)    NOT NULL,
    Dagsoort           VARCHAR(20)    NOT NULL,
    ReisVan            VARCHAR(50)    NOT NULL,
    ReisNaar           VARCHAR(50)    NOT NULL,
    ReisAfstand        INT            NOT NULL,
    ReisAantal         INT            NOT NULL,
    Overstap           DECIMAL(18,3)  NOT NULL,
    DuurTot            VARCHAR(30)    NOT NULL,
    DuurMin            VARCHAR(30)    NOT NULL,
    DuurMax            VARCHAR(30)    NOT NULL,
    Spreiding          VARCHAR(30)    NOT NULL,
    CONSTRAINT pk_rei PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Dagsoort, ReisVan,
        ReisNaar, ReisAfstand
    )
);
        """,
        "opbrengsten":"""
        CREATE TABLE IF NOT EXISTS mipov.opb (
    Concessiegebied      VARCHAR(100)   NOT NULL,
    Concessieverlener    VARCHAR(100)   NOT NULL,
    Concessiehouder      VARCHAR(100)   NOT NULL,
    Concessiedeel        VARCHAR(100)   NOT NULL,
    Concessiedatum       DATE           NOT NULL,
    Bestandsdatum        DATE           NOT NULL,
    JaarMaand            DATE           NOT NULL,
    LijnNummer           VARCHAR(50)    NOT NULL,
    Modaliteit           VARCHAR(10)    NOT NULL,
    ProductDrager        VARCHAR(20)    NOT NULL,
    ProductFamilie       VARCHAR(10)    NOT NULL,
    ProductOmschrijving  VARCHAR(200)   NOT NULL,
    ProductRitten        INT            NOT NULL,
    ProductRkms          DECIMAL(18,3)  NOT NULL,
    ProductOpbr          INT            NOT NULL,
    CONSTRAINT pk_opb PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, LijnNummer, Modaliteit,
        ProductDrager, ProductFamilie, ProductOmschrijving
    )
);
        """,
        "incidenten_en_calamiteiten":"""
        CREATE TABLE IF NOT EXISTS mipov.ica (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    LijnNummer         VARCHAR(50)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    IncidentRubriek    VARCHAR(20)   NOT NULL,
    IncidentCode       VARCHAR(10)   NOT NULL,
    IncidentAantal     INT           NOT NULL,
    CONSTRAINT pk_ica PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, LijnNummer, Modaliteit,
        IncidentRubriek, IncidentCode
    )
);
        """,
        "klantreacties_overzicht":"""
        CREATE TABLE IF NOT EXISTS mipov.kro (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    LijnNummer         VARCHAR(50)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    ReactieType        VARCHAR(20)   NOT NULL,
    ReactieRubriek     VARCHAR(30)   NOT NULL,
    ReactieCode        VARCHAR(10)   NOT NULL,
    ReactieAantal      INT           NOT NULL,
    CONSTRAINT pk_kro PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, LijnNummer, Modaliteit,
        ReactieType, ReactieRubriek, ReactieCode
    )
);
        """,
        "klantreacties_afhandeling":"""
        CREATE TABLE IF NOT EXISTS mipov.kra (
    Concessiegebied      VARCHAR(100)  NOT NULL,
    Concessieverlener    VARCHAR(100)  NOT NULL,
    Concessiehouder      VARCHAR(100)  NOT NULL,
    Concessiedeel        VARCHAR(100)  NOT NULL,
    Concessiedatum       DATE          NOT NULL,
    Bestandsdatum        DATE          NOT NULL,
    JaarMaand            DATE          NOT NULL,
    Modaliteit           VARCHAR(10)   NOT NULL,
    ReactieType          VARCHAR(20)   NOT NULL,
    ReactieRubriek       VARCHAR(30)   NOT NULL,
    ReactieCode          VARCHAR(10)   NOT NULL,
    ReactieAfhandelTijd  VARCHAR(20)   NOT NULL,
    ReactieTijdAantal    INT           NOT NULL,
    CONSTRAINT pk_kra PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, Modaliteit, ReactieType,
        ReactieRubriek, ReactieCode, ReactieAfhandelTijd
    )
);
        """,
        "vervoerbewijscontroles":"""
CREATE TABLE IF NOT EXISTS mipov.vvb (
    Concessiegebied    VARCHAR(100)  NOT NULL,
    Concessieverlener  VARCHAR(100)  NOT NULL,
    Concessiehouder    VARCHAR(100)  NOT NULL,
    Concessiedeel      VARCHAR(100)  NOT NULL,
    Concessiedatum     DATE          NOT NULL,
    Bestandsdatum      DATE          NOT NULL,
    JaarMaand          VARCHAR(10)   NOT NULL,
    LijnNummer         VARCHAR(50)   NOT NULL,
    Modaliteit         VARCHAR(10)   NOT NULL,
    AantalControles    INT           NOT NULL,
    AantalReizigers    INT           NOT NULL,
    AantalZonder       INT           NOT NULL,
    AantalUitrijd      INT           NOT NULL,
    AantalBoete        INT           NOT NULL,
    AantalOverig       INT           NOT NULL,
    CONSTRAINT pk_vvb PRIMARY KEY (
        Concessiegebied, Concessieverlener, Concessiehouder, Concessiedeel,
        Concessiedatum, Bestandsdatum, JaarMaand, LijnNummer, Modaliteit
    )
);
        """,
    }

    # def replace_tables(self):
    #     for filename in os.listdir(csv_dir):
    #         cur = self.con.cursor()
            
    #         cur.execute(
    #             "SELECT table_name FROM information_schema.tables WHERE table_schema = 'mipov';"
    #         )
    #         table = os.path.splitext(filename)[0].lower()
    #         tables = list(map(lambda x: x[0], cur.fetchall()))
    #         if not table in tables:
    #             print(f'Geen tabel voor {table}')
    #             continue

    #         print(f'Kopiëren van {table}...')

    #         abs_path = os.path.abspath(f'{csv_dir}/{filename}')

    #         cur.execute(
    #             f'COPY mipov.{table} FROM %s DELIMITER %s CSV HEADER',
    #             (abs_path, ';')
    #         )

    #         self.con.commit()

    def __init__(self):
        self.con = psycopg2.connect("dbname=ov user=maxbaktbrood password=ov")

        cur = self.con.cursor()

        cur.execute("CREATE SCHEMA IF NOT EXISTS mipov")

        cur.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'mipov';"
        )
        for name in cur.fetchall():
            cur.execute(f"DROP TABLE IF EXISTS mipov.{name[0]}")

        self.con.commit()

        for table_code in self.table_templates:
            table_query = self.table_templates[table_code]

            cur.execute(table_query)

        self.con.commit()

        cur.close()