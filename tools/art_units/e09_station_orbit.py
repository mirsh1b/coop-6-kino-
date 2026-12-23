"""Outer station: follow the two real objects on a level arc instead of
interpolating the look target straight through the camera's optical axis."""
from math import hypot
from e04_reels import at

def sweep(camera,root):
    # The clock, bystander and desk are existing unchanged authored subjects.
    # Side-wall waypoints make both pans go through the furnished shop rather
    # than the ceiling/floor. Keep all marks, film-time and end positions.
    keys=[(10,5.17,-1.13,2.14),(11.25,5.57,.96,1.63),
          (12.4,3.69,.99,1.44),(13.50,5.40,1.16,1.37),
          (15,4.43,-.315,1.07)]
    for k in camera:
        t=k[0]
        if not 10<t<15:continue
        gx,gy,gz=at(keys,t);x,y,_=at(root,t);d=hypot(gx-x,gy-y)
        k[1:3]=[round(x+.21*(gx-x)/d,6),round(y+.21*(gy-y)/d,6)]
        k[4:7]=[gx,gy,gz]
    return camera
