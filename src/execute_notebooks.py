from pathlib import Path
import nbformat, os, argparse
from nbclient import NotebookClient
p=argparse.ArgumentParser();p.add_argument('--mode',choices=['demo','real'],default='demo');args=p.parse_args();os.environ['OLIST_MODE']=args.mode
root=Path(__file__).resolve().parents[1]
for f in sorted((root/'notebooks').glob('*.ipynb')):
    nb=nbformat.read(f,as_version=4);NotebookClient(nb,timeout=300,kernel_name='python3',resources={'metadata':{'path':str(root)}}).execute();nbformat.write(nb,f);print('Executed',f.name,flush=True)
