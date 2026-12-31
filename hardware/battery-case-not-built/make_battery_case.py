"""Thicker rear shell + battery tray for the IW1RMM CYD keyer case.
Usage: python make_battery_case.py <folder with the original STLs> <out dir>
Needs: trimesh manifold3d numpy shapely.  Coordinates are those of the original STL
(floor inside z=-15, rim z=0..2, jacks at x=0, USB at x=90). All mm. Edit the sizes below."""
import sys, os, numpy as np, trimesh
from trimesh.creation import box as _box, cylinder
from trimesh.boolean import union, difference, intersection
# ---- MEASURE THESE ON THE REAL PARTS ----
CELL  = (76.0, 40.4, 6.5)     # battery length, width, thickness
CELL_CLEAR_Z = 1.0            # foam / swelling allowance
MOD_L, MOD_W, MOD_T = 22.3, 20.3, 1.6   # charger PCB: along USB axis, across, PCB thickness
USB_H = 3.2                   # USB-C shell height above the charger PCB
SW_Y, SW_Z = 9.0, 13.5        # rocker switch panel cut-out (width, height)
JACK_TOP = 14.0               # tallest thing on the keyer PCB above the case floor
CYD_USB = (12.0, 35.0, -4.5, 2.5)  # shared CYD USB opening y0,y1,z0,z1 (ports at y~18 micro, ~28 USB-C, from photo)
CYD_LOW = -4.5                # lowest point of the CYD parts (+wires)
# -----------------------------------------
TRAY_T, RIM_T, RIM_H = 1.6, 1.0, 4.0
S = round((-15 + JACK_TOP + 0.5 + TRAY_T + CELL[2] + CELL_CLEAR_Z) - CYD_LOW, 3)   # extra depth
F = -15 - S                   # new inside floor
TRAY_Z = F + JACK_TOP + 0.5   # tray underside
X0, X1, Y0, Y1 = 1.9, 88.0, 1.9, 54.1

def B(x0,x1,y0,y1,z0,z1):
    b=_box((x1-x0,y1-y0,z1-z0)); b.apply_translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); return b
def cut(m,*b): return intersection([m,B(*b)])
def ring(m,z):
    s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
    p,_=s.to_2D(to_2D=np.array([[1,0,0,0],[0,1,0,0],[0,0,1,-z],[0,0,0,1]],float)); return max(p.polygons_full,key=lambda q:q.area)
def ledge(x0,x1,y_wall,sign,d=2.6,h=5.0):
    """printable (45deg-ish) shelf on a long wall; top is at TRAY_Z"""
    from shapely.geometry import Polygon
    y=y_wall-sign*0.6; yy=y_wall+sign*d
    P=trimesh.convex.convex_hull(np.array([[x,a,b] for x in (x0,x1) for a,b in
        ((y,TRAY_Z),(yy,TRAY_Z),(yy,TRAY_Z-1),(y,TRAY_Z-1-(d+.6)))])); return P

def usb_cut():
    y0,y1,z0,z1=CYD_USB; return B(86.8,92,y0,y1,z0,z1)

def build(src):
    o=trimesh.load(src); BIG=200
    # The jack holes reach z=-1.95 and the USB notch z=-2.5, so split each end where it is plain.
    xm=45
    lowJ=cut(o,-5,xm,-5,60,-20,-1.5); lowU=cut(o,xm,95,-5,60,-20,-4)
    hiJ =cut(o,-5,xm,-5,60,-1.5,5);  hiU =cut(o,xm,95,-5,60,-4,5)
    for m in (lowJ,lowU): m.apply_translation([0,0,-S])
    eJ=trimesh.creation.extrude_polygon(ring(o,-1.2),S+.0); eJ.apply_translation([0,0,-1.5-S]); eJ=cut(eJ,-5,xm,-5,60,-50,5)
    eU=trimesh.creation.extrude_polygon(ring(o,-6.0),S); eU.apply_translation([0,0,-4-S]); eU=cut(eU,xm,95,-5,60,-50,5)
    rear=union([lowJ,lowU,eJ,eU,hiJ,hiU])
    # charger, standing on its long edge against the y=54 wall, USB-C through the jack wall
    by=52.0; fy=by-MOD_T-.3; zc=F+.3+MOD_W/2; yc=by-.15-MOD_T-USB_H/2
    add=[B(X0-.5,X0+MOD_L+.5,by,Y1+.5,F-.3,F+13),                         # back support
         B(X0+MOD_L+.5,X0+MOD_L+2.5,by-3,Y1+.5,F-.3,F+13),                # end stop
         B(X0+9,X0+13,fy-1.5,fy,F-.3,F+1.5),                              # front nub
         B(39,42,41.8,44.8,F-.3,TRAY_Z)]                                  # tray pillar
    add+=[ledge(3.5,11,Y0,1),ledge(36,44,Y0,1),ledge(79,86,Y0,1)]
    add=intersection([union(add),rear.convex_hull])   # keep supports inside the rounded corners
    rear=union([rear,add])
    sub=[B(-1,X0+.6,yc-USB_H/2-.6,yc+USB_H/2+.6,zc-5.1,zc+5.1),
         B(-1,1.0,yc-3.7,yc+3.7,zc-6.6,zc+6.6)]
    ys=43.8+SW_Y/2; zs=(F+6.3+1.0+SW_Z/2+ (CYD_LOW-1-SW_Z/2))/2
    sub.append(B(86,92,ys-SW_Y/2,ys+SW_Y/2,zs-SW_Z/2,zs+SW_Z/2))
    sub.append(usb_cut())
    rear=difference([rear]+sub)
    # tray
    tx1=X1-.35; ty0=Y0+.35; ty1=ty0+CELL[1]+.0+RIM_T
    t=[B(X0+.35,tx1,ty0,ty1,TRAY_Z,TRAY_Z+TRAY_T),
       B(12,tx1,ty1-RIM_T,ty1,TRAY_Z,TRAY_Z+TRAY_T+RIM_H)]
    cellx1=tx1-.2; cellx0=cellx1-CELL[0]
    t.append(B(cellx0-.2-RIM_T,cellx0-.2,ty0,ty0+8,TRAY_Z,TRAY_Z+TRAY_T+RIM_H))
    t.append(B(cellx0-.2-RIM_T,cellx0-.2,ty1-8,ty1,TRAY_Z,TRAY_Z+TRAY_T+RIM_H))
    tray=union(t)
    notch=[B(X0-1,cellx0-1.4,12,60,TRAY_Z-1,TRAY_Z+9)]
    # round the two low-y corners to clear the case's inside radius
    for cx,sx in ((X0+.35,1),(tx1,-1)):
        r=3.2; c=cylinder(r,20,sections=64); c.apply_translation([cx+sx*r,ty0+r,TRAY_Z])
        q=B(*sorted((cx-sx*.1,cx+sx*r)),ty0-.1,ty0+r,TRAY_Z-5,TRAY_Z+8); notch.append(difference([q,c]))
    tray=difference([tray]+notch)
    info=dict(S=S,F=F,TRAY_Z=TRAY_Z,total=7+16+S,cell=(cellx0,cellx1,ty0,ty0+CELL[1],TRAY_Z+TRAY_T,TRAY_Z+TRAY_T+CELL[2]),
      mod=(X0+.05,X0+.05+MOD_L,by-.15-MOD_T,by-.15,F+.3,F+.3+MOD_W),modparts=(X0+.05-1,X0+.05+MOD_L,by-.15-MOD_T-3.6,by-.15-MOD_T,zc-MOD_W/2+1.6,zc+MOD_W/2),
      sw=(71.5,88.5,ys-SW_Y/2+.05,ys+SW_Y/2-.05,zs-SW_Z/2+.05,zs+SW_Z/2-.05),flange=(ys-5.2,ys+5.2,zs-7.5,zs+7.5))
    return rear,tray,info
if __name__=='__main__':
    d,out=sys.argv[1:3]; r,t,i=build(os.path.join(d,'Case-Rear_Panel.stl')); print(i)
    f=difference([trimesh.load(os.path.join(d,'Case-Front_Panel.stl')),usb_cut()])
    for n,m in (('Case-Rear_Battery',r),('Battery_Tray',t),('Case-Front_2USB',f)):
        print(n,'watertight',m.is_watertight,'bodies',m.body_count,'size',m.extents.round(2)); m.export(os.path.join(out,n+'.stl'))
