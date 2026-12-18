"""Two Knocks. Original score cues in seconds, playable with FluidSynth."""
import ctypes as c
from ctypes.util import find_library
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt,oaconvolve
import sys
sr=48000
lib=c.CDLL(find_library('fluidsynth'))
ptr=c.c_void_p
ii=c.c_int
s=c.c_char_p
def signature(name,r,*args):
    f=getattr(lib,name)
    f.argtypes=args
    f.restype=r
    return f
settings=signature('new_fluid_settings',ptr)()
signature('fluid_settings_setnum',ii,ptr,s,c.c_double)(settings,b'synth.sample-rate',sr)
for k in ['reverb','chorus']:
    signature('fluid_settings_setint',ii,ptr,s,ii)(settings,('synth.'+k+'.active').encode(),0)
synth=signature('new_fluid_synth',ptr,ptr)(settings)
bank=signature('fluid_synth_sfload',ii,ptr,s,ii)(synth,(sys.argv[1] if len(sys.argv)>1 else '/usr/share/sounds/sf2/TimGM6mb.sf2').encode(),1)
assert bank>=0
signature('fluid_synth_program_select',ii,ptr,ii,ii,ii,ii)(synth,0,bank,0,0)
on=signature('fluid_synth_noteon',ii,ptr,ii,ii,ii)
off=signature('fluid_synth_noteoff',ii,ptr,ii,ii)
sound=signature('fluid_synth_write_float',ii,ptr,ii,ptr,ii,ii,ptr,ii,ii)
events=[]
def n(t,note,dur,vel):
    events.extend([(t,1,note,vel),(t+dur,0,note,vel)])
# Each phrase is allowed to ring out. Time between notes mirrors the taps.
def pair(t,a,b,d,v,lag=.60):
    n(t,a,d,v)
    n(t+lag,b,d-lag*.72,v-3)
def open5(t,root,d,v):
    n(t,root,d,v)
    n(t+.22,root+7,d-.24,v-5)
open5(.36,50,5.7,34)
pair(.88,69,65,4.35,44)
n(3.35,64,3.54,34)
n(6.6,62,3.38,34)
open5(8.61,46,5.1,30)
n(9.27,57,3.8,29)
n(11.9,65,2.1,34)
open5(13.45,48,3.03,29)
n(14.51,64,2.1,31)
n(16.66,53,4.5,31)
n(16.95,60,4.1,28)
pair(18.52,69,67,2.65,33,.98)
n(20.37,65,3,33)
open5(23.41,50,3.38,28)
n(24.03,64,2.9,31)
# piano rests for the wall
open5(34.15,46,4.15,33)
pair(34.54,69,65,3.91,38)
n(38.08,60,3.38,33)
n(38.59,55,2.35,28)
n(40.91,64,2.39,30)
# Return to the first image, one register lower.
open5(43.19,38,5.22,29)
pair(43.75,57,53,3.9,36)
n(46.43,52,2.9,31)
open5(48.95,46,4.97,27)
n(50.15,60,3.76,30)
n(51.5,65,2.8,33)
n(54.61,57,4.0,33)
n(55.01,64,3.16,30)
n(57.1,60,3.5,31)
open5(60,43,5.54,28)
pair(60.49,65,62,4.35,35)
n(64.93,58,3.66,27)
open5(66.16,48,4.76,26)
n(66.68,65,3.1,29)
n(69.23,64,2.74,30)
# Leave "I wanted my dad" and both pairs completely exposed.
open5(82.54,41,7.17,33)
pair(83.05,69,65,5.8,39)
n(84.51,60,5.98,34)
n(86.32,57,4.3,25)
n(89.24,67,2.12,28)
n(89.92,65,2.3,30)
length=92
out=np.zeros((sr*length,2),dtype='f')
pos=0
for t,play,note,velocity in sorted(events)+[(length,0,0,0)]:
    at=min(len(out),round(t*sr))
    if at>pos:
        sound(synth,at-pos,out.ctypes.data,pos*2,2,out.ctypes.data,pos*2+1,2)
    if at==len(out):break
    pos=at
    if play:on(synth,0,note,velocity)
    else:off(synth,0,note)
rng=np.random.default_rng(42)
def filt(x,cut,mode):
    return sosfilt(butter(2,cut,btype=mode,fs=sr,output='sos'),x,axis=0).astype('f')
out=filt(out,1950,'low')
out=filt(out,63,'high')
for i in range(2):
    t=np.arange(3*sr)/sr
    ir=filt(rng.normal(size=len(t)),[150,4400],'bandpass')*np.exp(-2.45*t)
    ir[:int(sr*.03)]=0
    ir=ir/np.linalg.norm(ir)
    wet=oaconvolve(out[:,i],ir.astype('f'))[:len(out)]
    out[:,i]+=wet*(np.linalg.norm(out[:,i])/np.linalg.norm(wet))*.50
out[-2*sr:]*=np.cos(np.linspace(0,np.pi/2,sr*2)[:,None])**2
out=out/np.max(np.abs(out))*.8
write('score.wav',sr,out)
