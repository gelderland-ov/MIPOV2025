import os
import pandas as pd
from db import MIPOV2025DB
import sqlite3

mipov_columns = {"ASL": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;HalteVan;LijnVan;HalteNaar;LijnNaar;AantalAansluit;AantalWelGeh;AantalNietGeh;AantalOnbekend", "BEZ": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Dagsoort;LijnNummer;LijnRichting;Modaliteit;Uurblok;Haltecode;Volgnummer;Afstand;RitAantal;Bezetting;MinBezet;MaxBezet;Percentiel15;Percentiel85", "DRG": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;Datum;LijnNummer;LijnRichting;LijnType;Modaliteit;EersteRit;EersteRit-DagOffset;LaatsteRit;LaatsteRit-DagOffset;AantalPlan;CapTotPlan;CapZitPlan;CapFietsPlan;CapAutoPlan;DrkPlan;DruPlan;AantalPubl;CapTotPubl;CapZitPubl;CapFietsPubl;CapAutoPubl;DrkPubl;DruPubl", "ICA": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;LijnNummer;Modaliteit;IncidentRubriek;IncidentCode;IncidentAantal", "IUS": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Dagsoort;Uurblok;Haltecode;LijnNummer;Modaliteit;AantalIn;AantalUit", "KRA": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Modaliteit;ReactieType;ReactieRubriek;ReactieCode;ReactieAfhandelTijd;ReactieTijdAantal", "KRO": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;LijnNummer;Modaliteit;ReactieType;ReactieRubriek;ReactieCode;ReactieAantal", "NVG": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;Datum;LijnNummer;LijnRichting;Modaliteit;RitNummer;Uitvalcode;DruUitval;DrkUitval;PercDru;PercDrk", "OPB": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;LijnNummer;Modaliteit;ProductDrager;ProductFamilie;ProductOmschrijving;ProductRitten;ProductRkms;ProductOpbr", "OVS": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Dagsoort;HalteVan;LijnVan;HalteNaar;LijnNaar;AantalOver", "REI": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Dagsoort;ReisVan;ReisNaar;ReisAfstand;ReisAantal;Overstap;DuurTot;DuurMin;DuurMax;Spreiding", "RIT": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Dagsoort;LijnNummer;Modaliteit;RitVan;RitNaar;RitAfstand;RitAantal;DuurTot;DuurMin;DuurMax;Spreiding", "VAP": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Dagsoort;LijnNummer;LijnRichting;Modaliteit;Haltetype;Haltecode;Punctype;AantalRitten;Voor121plus;Voor61-120;Voor46-60;Voor31-45;Voor16-30;Voor1-15;Na0-15;Na16-30;Na31-60;Na61-90;Na91-120;Na121-150;Na151-180;Na181-300;Na301-600;Na601-900;Na901plus;Onbekend", "VGR": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;Datum;LijnNummer;LijnRichting;LijnType;Modaliteit;RitAantal;RitDru;RitDrk", "VTG": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;Modaliteit;Bouwjaar;Kenteken;Nummer;Brandstof;Emissie;Eigendom;Toegankelijkheid;Merk;Model;Type;Huisstijl;Aandrijving;Entertainment;Catering;CapZit;CapSta;CapRol;CapFiets;CapAuto", "VVB": "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum;Bestandsdatum;JaarMaand;LijnNummer;Modaliteit;AantalControles;AantalReizigers;AantalZonder;AantalUitrijd;AantalBoete;AantalOverig"}

dim_network = set()
dim_lines = set()
known_directions = set()
known_dates = set()
known_months = set()
known_quay_codes = set()

dir_input = './input'
dir_output = './output'

db = MIPOV2025DB()
cur = db.con.cursor()

# Remove previously made files
for file in os.listdir(dir_output):
    os.remove(f'{dir_output}/{file}')


for file in os.listdir(dir_input):
    if os.path.isdir(f'{dir_input}/{file}'): continue

    # Get the information about and content of the file
    print(file)
    content = open(f'{dir_input}/{file}').read().splitlines()

    head = content.pop(0)

    content = list(filter(lambda x: x != "", content))

    if len(content) == 0: continue
    
    file_info = dict(zip(
        ('filetype','carrier','network','yearmonth'),
        os.path.splitext(file)[0].split('_')        
    ))

    # Check if columns are the expected ones
    if mipov_columns[file_info['filetype']] != head:
        print(f'Ongeldig bestand {file_info['filetype']} door {file_info['carrier']}! {file}')
        continue

    # Save fact in joined file
    output_file_path = f'{dir_output}/{file_info['filetype']}.csv'  

    if not os.path.exists(output_file_path):
        open(output_file_path, 'w').write(head)
    
    open(output_file_path, 'a').write(f'\n{"\n".join(content)}')

    file_df = pd.read_csv(f'{dir_input}/{file}', sep=';').astype('str')

    # q = f'''
    #     INSERT INTO mipov.{file_info['filetype'].lower()}(
    #     {", ".join(list(map(lambda x: f'"{x}"', file_df.columns)))}
    #     ) VALUES ({", ".join(["%s"] * len(file_df.columns))})
    #     ON CONFLICT DO NOTHING
    # '''

    # for index, row in file_df.iterrows():
    #     cur.execute(q, tuple(row))
    # db.con.commit()

    # Get dimensions
    dim_network.update(map(lambda x: tuple(x), file_df[[
     "Concessiegebied", "Concessieverlener", "Concessiehouder", "Concessiedeel", "Concessiedatum"
    ]].replace({float('nan'): None}).values.tolist()))

    if 'LijnNummer' in head.split(';'):
        dim_lines.update(map(lambda x: tuple(x), file_df[[
        "LijnNummer"
        ]].replace({float('nan'): None}).values.tolist()))
        if 'LijnRichting' in head.split(';'):
            known_directions.update(map(lambda x: tuple(x), file_df[[
            "LijnRichting"
            ]].replace({float('nan'): None}).values.tolist()))
    
    if 'Datum' in head.split(';'):
        known_dates.update(map(lambda x: tuple(x), file_df[[
            "Datum"
        ]].replace({float('nan'): None}).values.tolist()))
    if 'JaarMaand' in head.split(';'):
        known_months.update(map(lambda x: tuple(x), file_df[[
            "JaarMaand"
        ]].replace({float('nan'): None}).values.tolist()))

    if 'Haltecode' in head.split(';'):
        known_quay_codes.update(map(lambda x: tuple(x), file_df[[
            "Haltecode"
        ]].replace({float('nan'): None}).values.tolist()))


# Save dimensions
open(f'{dir_output}/DIM_CONCESSIE.csv', 'w').write(
    "Concessiegebied;Concessieverlener;Concessiehouder;Concessiedeel;Concessiedatum\n" +
    "\n".join(map(lambda x: ";".join(map(lambda x:str(x), x)), dim_network))
)
open(f'{dir_output}/BEKEND_LIJN.csv', 'w').write(
    "LijnNummer\n" +
    "\n".join(map(lambda x: ";".join(map(lambda x:str(x), x)), dim_lines))
)
open(f'{dir_output}/BEKEND_RICHTING.csv', 'w').write(
    "LijnRichting\n" +
    "\n".join(map(lambda x: ";".join(map(lambda x:str(x), x)), known_directions))
)
open(f'{dir_output}/BEKEND_DAG.csv', 'w').write(
    "Datum\n" +
    "\n".join(map(lambda x: ";".join(map(lambda x:str(x), x)), known_dates))
)
open(f'{dir_output}/BEKEND_MAAND.csv', 'w').write(
    "JaarMaand\n" +
    "\n".join(map(lambda x: ";".join(map(lambda x:str(x), x)), known_months))
)
open(f'{dir_output}/BEKEND_HALTECODE.csv', 'w').write(
    "Haltecode\n" +
    "\n".join(map(lambda x: ";".join(map(lambda x:str(x), x)), known_quay_codes))
)

db_path = f'{dir_output}/mipov.db'
con = sqlite3.connect(db_path)

for file in os.listdir(dir_output):
    file_path = f'{dir_output}/{file}'
    if file_path == db_path: continue

    print(f'{os.path.splitext(file)[0]} naar SQLITE...')

    file_df = pd.read_csv(file_path, sep=';', decimal=',', low_memory=False)

    file_df.to_sql(os.path.splitext(file)[0], con, index=False)



