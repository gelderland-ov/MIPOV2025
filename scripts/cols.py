import os
import pandas
import json

output = {}

for file in os.listdir('./output'):
    content = open(f'./input/{file}').read().splitlines()

    head = content.pop(0)
    
    file_info = dict(zip(
        ('filetype','carrier','network','yearmonth'),
        os.path.splitext(file)[0].split('_')        
    ))

    selected_list = output.setdefault(file_info['filetype'], set())
    selected_list.add(head)

open('debug.json', 'w').write(json.dumps(output, default=lambda x: list(x)))
    


