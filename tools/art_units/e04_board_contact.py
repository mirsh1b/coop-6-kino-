"""Constrain the existing performance to the public board's near face.
Coordinates are measured in metres: the enamel leans 0.121 m per vertical metre.
The held metal settles on this surface; the paper and fingers stay in front.
"""
def keep_near_face(actor,props):
 # Ease the performer back from the board while preserving the previous cut's held feet.
 # This opens a real workspace on his own side instead of pulling his arms into his coat.
 for k in actor['root']:
  f=min(1.,k[0]/1.8);f=f*f*(3-2*f)
  k[1]=round(k[1]+.20*f,6);k[2]=round(k[2]-.19*f,6)
 for side,hand in actor['hands'].items():
  for key in hand['keys']:
   key[2]=round(min(key[2],2.676-.121*key[3]-(.069 if side=='l' else .061)),6)
 for name,offset in [('e04_letter',-.063),('e04_letter_sleeve',-.120)]:
  for key in props[name]['transform']:key[2]=round(key[2]+offset,6)
