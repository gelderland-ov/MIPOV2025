from zipfile import ZipFile, is_zipfile
import os
import gzip
from io import BytesIO
import xml.etree.ElementTree as ET
import pandas as pd

ns = {
    'n':'http://www.netex.org.uk/netex',
    'gml':"http://www.opengis.net/gml/3.2"
}

input_folder = './input/Netex voor lijnenscript'
output_folder = './output'

dim_table = set()

for file in os.listdir(input_folder):
    if is_zipfile(f'{input_folder}/{file}'):
        netex_zip = ZipFile(f'{input_folder}/{file}')
        for index, name in enumerate(netex_zip.namelist()):
            print(f'ZIP: Bestand {index}/{len(netex_zip.namelist())}: {name}')
            split_path = os.path.splitext(name)

            if split_path[1] == '.gz':
                file = netex_zip.open(name, 'r')
                content = file.read()
                gzip_file = gzip.open(BytesIO(content), 'r')
                content = gzip_file.read().decode(encoding='utf-8')
            
                tree = ET.fromstring(content)
                root = tree

                compositeFrames = root.findall('./n:dataObjects/n:CompositeFrame', ns)
                for compositeFrame in compositeFrames:
                    service = compositeFrame.find('./n:frames/n:ServiceFrame', ns)
                    lines = service.findall(f"./n:lines/n:Line", ns)

                    if len(lines) == 0:
                        raise Exception('Geen lijnen')

                    for line in lines:
                        route_data = {
                            "line_number":None,
                            "line_name":None,
                            "line_code":None,
                            "mode_of_transport":None
                        }

                        line_number_el = line.find('./n:PublicCode', ns)
                        if line_number_el is not None:
                            route_data['line_number'] = line_number_el.text
                        
                        line_name_el = line.find('./n:Name', ns)
                        if line_name_el is not None:
                            route_data['line_name'] = line_name_el.text
                        
                        line_code_el = line.find('./n:PrivateCode[@type="LinePlanningNumber"]', ns)
                        if line_code_el is None:
                            line_code_el = line.find('./n:privateCodes/n:PrivateCode[@type="LinePlanningNumber"]', ns)
                        if line_code_el is not None:
                            route_data['line_code'] = line_code_el.text
                        else: 
                            # for child in line: print(child.tag)
                            # print('---')
                            # for child in line.find('./n:privateCodes', ns): print(child.tag)
                            raise Exception(ET.dump(line))

                        mode_of_transport_el = line.find('./n:TransportMode', ns)
                        if mode_of_transport_el is not None:
                            route_data['mode_of_transport'] = mode_of_transport_el.text
                        
                        dim_table.add((route_data['line_code'], route_data['line_number'], route_data['line_name'], route_data['mode_of_transport']))
                
pd.DataFrame.from_records(list(dim_table)).set_axis(['line_code', 'line_number', 'line_name', 'line_mode_of_transport'], axis=1).to_csv(f'{output_folder}/DIM_LIJN.csv', sep=';', index=False)