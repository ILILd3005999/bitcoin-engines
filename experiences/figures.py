import json
from pathlib import Path
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]/'validation'/'results'
def read(name):return json.loads((root/(name+'.json')).read_text())
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':160})
D=read('double_12');M=read('mining_12')
fig,ax=plt.subplots(figsize=(7.1,3.8))
for z in [1,3,6]:
 r=[x for x in D if x['z']==z];ax.plot([x['q'] for x in r],[x['v_n'] for x in r],marker='o',label=f'z = {z}')
ax.set_yscale('log');ax.set(xlabel='Part de puissance q',ylabel='Estimation v_n (récompenses de bloc)',title='Double dépense — prototype non certifié');ax.grid(alpha=.22);ax.legend();fig.tight_layout();fig.savefig(root/'double_exploration.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(7.1,3.8))
for g in [0,.5,1]:
 r=[x for x in M if x['gamma']==g];ax.plot([x['alpha'] for x in r],[x['rho_hat'] for x in r],marker='o',label=f'γ = {g:g}')
ax.plot([.1,.4],[.1,.4],'--',color='gray',label='Minage honnête');ax.set(xlabel='Part de puissance α',ylabel='Revenu relatif',title='Minage optimal — Lmax = 30');ax.grid(alpha=.22);ax.legend();fig.tight_layout();fig.savefig(root/'mining_exploration.png');plt.close(fig)
import numpy as np
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch
P=read('policy_example');N=12;names=['adopt','override','match','wait'];mat=np.full((N+1,N+1),np.nan)
for r in P['policy']:
 if r['fork']=='relevant' and r['a']<=N and r['h']<=N:mat[r['a'],r['h']]=names.index(r['action'])
colors=['#dce7ef','#a7ded1','#f4da9c','#c9d4f7'];fig,ax=plt.subplots(figsize=(6,4.7));cmap=ListedColormap(colors);ax.imshow(mat,origin='lower',cmap=cmap,norm=BoundaryNorm(np.arange(-.5,4.5),4));ax.set(xlabel='h — blocs honnêtes',ylabel='a — blocs privés',title='Politique : α=0,4 ; γ=0,5 ; fork=relevant');ax.set_xticks(range(N+1));ax.set_yticks(range(N+1));ax.legend(handles=[Patch(facecolor=c,label=n) for c,n in zip(colors,names)],loc='upper center',bbox_to_anchor=(.5,-.13),ncol=4,frameon=False);fig.tight_layout();fig.savefig(root/'policy_map.png');plt.close(fig)
