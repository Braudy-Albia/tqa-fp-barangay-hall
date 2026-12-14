import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, Circle
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images") + os.sep
G="#1f6f4a"

# ---------- Use case diagram ----------
fig, ax = plt.subplots(figsize=(9,6.2)); ax.set_xlim(0,100); ax.set_ylim(0,70); ax.axis("off")
ax.add_patch(Rectangle((26,3),48,64,fill=False,lw=1.8,ec=G))
ax.text(50,64,"Barangay Certificate Request System",ha="center",fontsize=11,weight="bold",color=G)
ucs = {
 "UC-01 Submit Certificate\nRequest":(50,52),
 "UC-02 Track My Requests":(50,36),
 "UC-03 Process and Release\nRequest":(50,20),
 "Log in":(50,8.5),
}
for t,(x,y) in ucs.items():
    ax.add_patch(Ellipse((x,y),38,10 if "\n" in t else 8,fc="#e8f3ec",ec=G,lw=1.5))
    ax.text(x,y,t,ha="center",va="center",fontsize=8.5)
def actor(x,y,label):
    ax.add_patch(Circle((x,y+7),2,fill=False,lw=1.5))
    ax.plot([x,x],[y+5,y],c="k",lw=1.5); ax.plot([x-3,x+3],[y+3.5,y+3.5],c="k",lw=1.5)
    ax.plot([x,x-3],[y,y-4],c="k",lw=1.5); ax.plot([x,x+3],[y,y-4],c="k",lw=1.5)
    ax.text(x,y-7,label,ha="center",fontsize=9,weight="bold")
actor(10,40,"Resident"); actor(90,28,"Barangay Secretary")
for y in (52,36,8.5): ax.plot([13,31],[44,y],c="#444",lw=1)
for y in (20,8.5): ax.plot([87,69],[32,y],c="#444",lw=1)
ax.text(50,-1,"UC-01, UC-02 and UC-03 each include Log in (<<include>>). Both actors use Log in.",ha="center",fontsize=7,color="#555")
fig.savefig(S+"usecase.png",dpi=170,bbox_inches="tight"); plt.close(fig)

# ---------- wireframes ----------
def frame(title, reqs, draw, name, h=70):
    fig, ax = plt.subplots(figsize=(8,5.6)); ax.set_xlim(0,100); ax.set_ylim(0,h); ax.axis("off")
    ax.add_patch(Rectangle((1,1),98,h-2,fill=False,lw=1.5,ec="#333"))
    ax.add_patch(Rectangle((1,h-9),98,8,fc=G,ec="#333"))
    ax.text(4,h-5,"Barangay Certificate Request System",color="w",fontsize=9,weight="bold",va="center")
    ax.text(96,h-5,"My Requests | New Request | Log out",color="w",fontsize=7,ha="right",va="center")
    ax.text(4,h-14,title,fontsize=11,weight="bold")
    draw(ax)
    ax.text(50,-1.5,"Covers: "+reqs,ha="center",fontsize=8.5,color="#a00",weight="bold")
    fig.savefig(S+name,dpi=170,bbox_inches="tight"); plt.close(fig)
def field(ax,x,y,w,label,val="",err=None):
    ax.text(x,y+4.2,label,fontsize=7.5)
    ax.add_patch(Rectangle((x,y),w,3.6,fc="#fff",ec="#666")); ax.text(x+1,y+1.8,val,fontsize=7,va="center",color="#555")
    if err: ax.text(x,y-1.8,err,fontsize=6.5,color="#c00")
def btn(ax,x,y,w,t,fc=G,tc="w"):
    ax.add_patch(FancyBboxPatch((x,y),w,4,boxstyle="round,pad=0.2",fc=fc,ec=G)); ax.text(x+w/2,y+2,t,ha="center",va="center",fontsize=7.5,color=tc,weight="bold")

def m1(ax):
    field(ax,5,43,40,"Document type *","Barangay Clearance (PHP 100)  v")
    ax.text(5,40.3,"Fee: PHP 100",fontsize=7,color=G,weight="bold")
    field(ax,52,43,43,"Full name *","Juan Dela Cruz (demo)")
    field(ax,5,31,40,"Purok *","Purok 2")
    field(ax,52,31,43,"Contact number (09XXXXXXXXX) *","09171234567")
    field(ax,5,19,90,"Purpose * (5 to 200 characters)","Help","Purpose must be 5 to 200 characters.")
    btn(ax,5,6,22,"Submit Request"); btn(ax,30,6,14,"Cancel","#fff",G)
    ax.text(50,8,"On success: reference BRGY-2026-0013 and fee shown",fontsize=7,color=G)
def m2(ax):
    cols=[("Reference",5),("Document",25),("Fee",52),("Status",64),("Submitted",82)]
    for c,x in cols: ax.text(x,47,c,fontsize=8,weight="bold")
    ax.plot([4,96],[45.5,45.5],c="#333",lw=1)
    rows=[("BRGY-2026-0013","Barangay Clearance","PHP 100","Pending","2026-12-14"),
          ("BRGY-2026-0002","Cert. of Residency","PHP 50","Ready for release","2026-12-08"),
          ("BRGY-2026-0001","Barangay Clearance","PHP 100","Released","2026-12-02")]
    for i,r in enumerate(rows):
        y=41-i*6
        for (c,x),v in zip(cols,r): ax.text(x,y,v,fontsize=7.5)
        ax.plot([4,96],[y-2,y-2],c="#ccc",lw=.6)
    btn(ax,5,10,24,"New Request"); ax.text(36,11.5,"Shows only the logged-in resident's own requests",fontsize=7,color="#555")
def m3(ax):
    field(ax,5,48,30,"Search reference or name","BRGY-2026-")
    field(ax,38,48,20,"Status","Pending  v"); field(ax,61,48,22,"Document type","All  v")
    btn(ax,86,48,9,"Search")
    cols=[("Reference",5),("Name",25),("Document",45),("Fee",64),("Status",74)]
    for c,x in cols: ax.text(x,40,c,fontsize=8,weight="bold")
    ax.plot([4,96],[38.5,38.5],c="#333",lw=1)
    for i,r in enumerate([("BRGY-2026-0003","Demo Resident A","Cert. of Indigency","PHP 0","Pending"),("BRGY-2026-0005","Demo Resident B","Cert. of Indigency","PHP 0","Pending")]):
        y=35-i*7
        for (c,x),v in zip(cols,r): ax.text(x,y,v,fontsize=7.5)
        btn(ax,84,y-1.5,7,"Next"); 
    ax.add_patch(Rectangle((5,6),90,13,fc="#f7f7f7",ec="#888",ls="--"))
    ax.text(7,16,"Row actions: Move to next status | Edit | Delete (asks to confirm)",fontsize=7.5)
    ax.text(7,11,"Released requests show 'Final, no changes'. Release asks for claimant name and date.",fontsize=7.5)

frame("Screen 1: New Certificate Request","FR-03, FR-04, FR-05, NFR-02",m1,"mock1.png")
frame("Screen 2: My Requests (Resident)","FR-05, FR-06",m2,"mock2.png")
frame("Screen 3: All Requests (Secretary)","FR-07, FR-08, FR-09, FR-10, FR-11",m3,"mock3.png")
