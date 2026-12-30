"""Exhaustive, zero-delay Boolean verification of the mapped 8x8 multiplier.
Uses the exact single-output Boolean functions in the downloaded Liberty libraries.
This is not SDF timing simulation or layout LVS.
"""
from pathlib import Path
import ast,json,re
import numpy as np
here=Path(__file__).resolve().parent
root=here.parent.parent
mod=json.loads((here/'results/mul8.json').read_text())['modules']['mul8']
cells=mod['cells']
needed={c['type'] for c in cells.values()}
funcs={}
for path in (root/'platforms/asap7/lib/NLDM').glob('*RVT_TT*.lib'):
 text=path.read_text()
 blocks=list(re.finditer(r'^\s{2}cell\s*\(([^)]+)\)\s*\{',text,re.M))
 for i,m in enumerate(blocks):
  typ=m.group(1)
  if typ not in needed:continue
  body=text[m.end():blocks[i+1].start() if i+1<len(blocks) else len(text)]
  expressions=re.findall(r'^\s+function\s*:\s*"([^"]+)"',body,re.M)
  assert expressions,typ
  # First is signal output function; other entries are power-down functions.
  f=expressions[0].replace('!','~').replace('*','&').replace('+','|')
  funcs[typ]=ast.parse(f,mode='eval').body
assert set(funcs)==needed
n=65536
mask=(1<<n)-1
bits={}
a=np.arange(n,dtype=np.uint32)&255
b=np.arange(n,dtype=np.uint32)>>8
def packed(v):return int.from_bytes(np.packbits(v.astype(np.uint8),bitorder='little').tobytes(),'little')
for name,values in [('a',a),('b',b)]:
 for i,net in enumerate(mod['ports'][name]['bits']):bits[net]=packed((values>>i)&1)
bits['0']=0;bits['1']=mask
def value(node,env):
 if isinstance(node,ast.Name):return env[node.id]
 if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.Invert):return (~value(node.operand,env))&mask
 if isinstance(node,ast.BinOp):
  l,r=value(node.left,env),value(node.right,env)
  if isinstance(node.op,ast.BitAnd):return l&r
  if isinstance(node.op,ast.BitOr):return l|r
  if isinstance(node.op,ast.BitXor):return l^r
 raise ValueError(ast.dump(node))
pending=list(cells.items())
while pending:
 rest=[]
 for name,c in pending:
  inputs={p:v[0] for p,v in c['connections'].items() if c['port_directions'][p]=='input'}
  outputs=[v[0] for p,v in c['connections'].items() if c['port_directions'][p]=='output']
  assert len(outputs)==1 and all(len(v)==1 for v in c['connections'].values()),name
  if any(v not in bits for v in inputs.values()):rest.append((name,c));continue
  bits[outputs[0]]=value(funcs[c['type']],{p:bits[v] for p,v in inputs.items()})
 assert len(rest)<len(pending),'netlist not a DAG or unresolved signal'
 pending=rest
gold=a*b
for i,net in enumerate(mod['ports']['p']['bits']):
 mismatch=bits[net]^packed((gold>>i)&1)
 assert mismatch==0,(i,mismatch.bit_count())
print(f'PASS: {n} input pairs × {len(mod["ports"]["p"]["bits"])} output bits, mapped cells={len(cells)}; zero-delay Boolean match to a*b.')
