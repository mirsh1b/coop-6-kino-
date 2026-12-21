"""Retain the actual occupied post and hands through the benign resolution of E09.S05."""
from copy import deepcopy
from pathlib import Path
from e09_threshold_reverse import ROOT,read,write,reverse
from merge_unit import write as merge

def build(root=ROOT):
 root=Path(root);gr=read(root/'art/units/E09.json')['shots'];out={}
 for target,source,seat in [('09','10','denis'),('10','09','vera')]:
  key='E09.S05.P'+target;opposite=gr['E09.S05.P'+source];base=deepcopy(gr[key]);file='assets/visual/clips/e09_threshold_safe_'+seat+'.json';write(root/file,reverse(read(root/opposite['clip']),seat))
  base['insideVeraCut']={'clip':file,'dressing':deepcopy(opposite['dressing'])};out[key]=base
 return merge(root,'E09',{'schema':1,'shots':out},out,replace=True)
if __name__=='__main__':build()
