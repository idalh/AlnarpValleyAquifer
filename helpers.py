import numpy as np
def load_flexible_numeric_data(filepath):
    import numpy as np
    numeric_data = []
    with open(filepath, 'r') as file:
        for line in file:
            try:
                # Attempt to convert each value in the line to a float
                numeric_row = [float(x) for x in line.split()]
                numeric_data.append(numeric_row)
            except ValueError:
                # Ignore lines that cannot be converted
                continue
    # Use `dtype=object` to allow variable-length rows
    return np.array(numeric_data, dtype=object)



def replace_values_in_pe(pe=None,T1=None,nrow=None,nlay=None):
    for column in pe.columns:

        exclusions = ['wel','rch','ghb', 'cn', 'pp','riv','lak','sfr','drn']
        if any(excl in column for excl in exclusions): # skip the column if it is wel, rch, ghb
            continue
        index = column.split(':')[1].split('layer')[0]
        i = nrow - int(column.split('i:')[1].split('_')[0])           
        j = int(column.split('j:')[1].split('_')[0]) - 1 # zero based
        if 'distop' in column:
            pe.loc[:, column] = T1.Geol.surfaces_by_piles['Pile_1'][:,0,i,j].squeeze() 

        elif 'disbotm' in column:
            layer = int(column.split('layer')[1][0]) - 1 
            pe.loc[:,column] = T1.Geol.surfaces_bot_by_piles['Pile_1'][:,layer,i,j].squeeze()
        else:
            layer = int(column.split('layer')[1][0]) -1  
            pe.loc[:,column] = T1.Geol.prop_values[index][:,:,:,layer,i,j].squeeze() 
    return pe


# Prepocess porosity
def pre_process_porosity(mpbas_file, ws):
    import os
    with open(mpbas_file, "r") as f:
        lines = f.readlines()
    lines = lines[3:]
    i=0
    index = 1
    len(lines)
    porosity = []
    for line in lines:
        if line.startswith('INTERNAL'): # something to stop it when it is at the end of the file
            output_file = f"grevie.ep_layer{i + 1}.txt"
            with open(os.path.join(ws, output_file), "w") as f:
                for p in porosity:
                    f.write(f"{p}\n")
            i += 1
            porosity = []
            index += 1

        elif index < len(lines):
            porosity.append(line.strip())
            index+=1

        else: #this is at the end of the file.
            porosity.append(line.strip())
            output_file = f"grevie.ep_layer{i + 1}.txt"
            with open(os.path.join(ws, output_file), "w") as f:
                for p in porosity:
                    f.write(f"{p}\n")

def porosity_to_mpbas(ws='.'):
    import os
    mpbas_file = 'grevie_abs_wells_bw.mpbas'
    porosity_files = ['grevie.ep_layer1.txt',
                      'grevie.ep_layer2.txt',
                      'grevie.ep_layer3.txt']
    # Read the original file to get the structure of INTERNAL statements
    with open(mpbas_file, "r") as infile:
        original_lines = infile.readlines()
    internal_lines = []
    for line in original_lines:
        if line.startswith('INTERNAL'):
            internal_lines.append(line)

    with open(os.path.join('grevie_abs_wells_bw.mpbas'), "w") as f:
        for line in original_lines[:2]:
            f.write(line)
        for file, inter_line in zip(porosity_files, internal_lines):
            #print(file, inter_line)
            f.write(f"{inter_line}")
            with open(file, "r") as layer:
                plines = layer.readlines()
            for line in plines:
                f.write(line)

def log_array_files(ws='.'):
    import numpy as np
    import os
    print('logging array files check')
    arr_files = ['grevie.npf_k_layer1.txt',
                 'grevie.npf_k_layer2.txt',
                 'grevie.npf_k_layer3.txt',
                 'grevie.npf_k33_layer1.txt',
                 'grevie.npf_k33_layer2.txt',
                 'grevie.npf_k33_layer3.txt',
                 'grevie.ep_layer1.txt',
                 'grevie.ep_layer2.txt',
                 'grevie.ep_layer3.txt',
                 'grevie.rcha_recharge_1.txt'
                 ]

    for arr_file in arr_files:
        if 'rcha_recharge' in arr_file:
       # if 'ep_layer' in arr_file:
            arr = np.loadtxt(os.path.join(ws, arr_file))
            arr = np.nan_to_num(arr, nan=9999)
            np.savetxt(os.path.join(ws, f'obs_{arr_file}'), arr)

        else:
            arr = np.loadtxt(os.path.join(ws, arr_file))
            arr = np.nan_to_num(arr, nan=9999)
            np.savetxt(os.path.join(ws, f'obs_log_{arr_file}'),  np.log10(arr))
    print('Array parameter files (obs) processed.')
    return


def extract_hds_arrays_and_list_df(ws='.'):
    import flopy
    import numpy as np
    import os
    print(f'this is the current directory:{os.getcwd()}')
    print(f'this is the working directory:{ws}')
    # Save heads
    sim_hds = flopy.utils.HeadFile(os.path.join(ws, 'grevie.hds'))
    sim_hds = sim_hds.get_data().flatten()
    np.savetxt(os.path.join(ws, 'simulated_heads.txt'), sim_hds, fmt="%15.6E")

    # Save budget
    lst = flopy.utils.Mf6ListBudget(os.path.join(ws, 'grevie.lst'))
    inc,cum = lst.get_dataframes(diff=False, start_datetime=None)
    inc.columns = inc.columns.map(lambda x: x.lower().replace("_","-"))
    inc.index.name = "totim"
    inc.to_csv(os.path.join(ws, 'budget.csv'))
    return

