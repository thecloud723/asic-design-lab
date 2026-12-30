import csv, pathlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
data={r['circuit']:r for r in csv.DictReader(open('summary.csv'))}
pre=['STD28X2','TFA16','YANG26_PHYS32'];post=['STD75T_RC','TFA16_RCA','YANG26_RC270','YANG26_RC324'];labs=['28T\n2Fin x2','16T','26T/32phys\n2Fin x2'];lpost=['28T\n7.5T 3Fin','16T A\n12T','26T\n7.5T','26T\n9T']
fig,ax=plt.subplots(2,2,figsize=(13,8),layout='constrained')
for col,ids,ls,heading in [(0,pre,labs,'PRE-LAYOUT (same 2Fin)'),(1,post,lpost,'RC POST-LAYOUT (drive/Fin differ)')]:
 x=np.arange(len(ids));c=['#526574','#7d9bb9','#b8203b','#cd805d'][:len(ids)]
 vdd=np.array([float(data[k]['DUT_VDD_fJ'])for k in ids]);drv=np.array([float(data[k]['driver_input_fJ'])for k in ids])
 a=ax[0,col];a.bar(x,vdd,color=c,label='DUT supply');a.bar(x,drv,bottom=vdd,color=c,alpha=.4,label='Driver + input sources')
 for i,v in enumerate(vdd+drv):a.text(i,v+.02,f'{v:.3f}',ha='center')
 a.set_ylim(0,1.55);a.set_xticks(x,ls);a.set_ylabel('fJ / directed transition');a.set_title(heading+' — energy');a.legend(fontsize=9)
 a=ax[1,col]
 for i,(key,tx)in enumerate([('total_max_ps','Max delay'),('max_output_slew_ps','Slowest output slew')]):
  d=[float(data[k][key])for k in ids];a.bar(x+(i-.5)*.34,d,width=.34,color=('#7c4653' if i==0 else '#6682a1'),label=tx)
  for k,v in enumerate(d):a.text(k+(i-.5)*.34,v+.6,f'{v:.1f}',ha='center',fontsize=9)
 a.set_ylim(0,75);a.set_xticks(x,ls);a.set_ylabel('ps');a.set_title(heading+' — delay / slew');a.legend(fontsize=9)
 for a in [ax[0,col],ax[1,col]]:a.grid(axis='y',alpha=.2)
fig.suptitle('iCAST 2025 topology — independent ASAP7 adaptation\n0.7V TT, same 2Fin input driver, 1fF per output, 56 directed transitions',fontsize=15,fontweight='bold')
fig.savefig('icast_asap7_comparison.png',dpi=160)
