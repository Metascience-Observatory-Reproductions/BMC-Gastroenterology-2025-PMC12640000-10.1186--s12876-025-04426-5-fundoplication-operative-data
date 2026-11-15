import json,glob,sys
for f in sorted(glob.glob('out_*/*.json')):
    d=json.load(open(f)); print(f,'hits',len(d['hits']),'seqs',d['n_sequences'],'sec',d['seconds'],'err',d['error'])
    for h in d['hits']:
        print('  ',h['family'],h['generator'],h['seed'],h['offset'],h['n'],round(h['excess_bits']))
