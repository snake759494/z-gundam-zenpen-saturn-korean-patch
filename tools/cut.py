import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
import glob
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
d=Disc(glob.glob(R+'/rom/*Track 1*.bin')[0]); F={n:(l,z) for n,l,z in d.files()}
def get(n):
    l,z=F[n]; return d.sec(l,(z+2047)//2048)[:z]
