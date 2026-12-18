import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
occ=np.load('air10.npy'); o=np.load('air10_origin.npy'); P=o[3]; nx,ny,nz=occ.shape
X=o[0]+np.arange(nx)*P; Y=o[1]+np.arange(ny)*P; Z=o[2]+np.arange(nz)*P
cm=matplotlib.colors.ListedColormap(['#5b6573','#dbeafe'])
fig,ax=plt.subplots(3,1,figsize=(15,17),gridspec_kw={'height_ratios':[1.6,1,1]})
a=ax[0]; i=np.argmin(abs(X+400))
a.imshow(occ[i].T,origin='lower',extent=[Y[0]-5,Y[-1]+5,Z[0]-5,Z[-1]+5],cmap=cm)
a.set_title('Section through the instrument shelves, 400 mm in front of the stack-frame corridor (light = air, grey = solid)')
for y in (520,1600,2660): a.axvline(y,color='k',ls=':',lw=.8)
for txt,(y,z) in {'Cabinet 1':(-20,950),'Cabinet 2':(1060,950),'Cabinet 3':(2130,950),'Cabinet 4':(3200,950),
 'IS FLO bay':(1060,740),'FLO':(1060,150),'IS RX bay':(2130,740),'small pocket\n(?)':(340,820),'MW1 / MW2 /\ndislodger (upper)':(1830,560),'IMAGER':(2300,460),'RX (lower)':(2300,-250)}.items():
    a.text(y,z,txt,ha='center',va='center',fontsize=10,color='#b91c1c',weight='bold')
a.set_xlabel('y (mm), along the line of cabinets'); a.set_ylabel('z (mm)')
for k,(z,t) in zip((1,2),[(0,'Plan at z = 0 (lower shelf level)'),(500,'Plan at z = 500 (upper shelf level)')]):
    a=ax[k]; kk=np.argmin(abs(Z-z)); a.imshow(occ[:,:,kk],origin='lower',extent=[Y[0]-5,Y[-1]+5,X[0]-5,X[-1]+5],cmap=cm,aspect='equal')
    a.set_title(t+'; corridor is x -210..+220, shelves stick out to x -1010'); a.set_xlabel('y (mm)'); a.set_ylabel('x (mm)')
    for y in (520,1600,2660): a.axvline(y,color='k',ls=':',lw=.8)
ax[1].text(1060,-450,'FLO',color='#b91c1c',weight='bold',ha='center'); ax[1].text(2200,-700,'RX',color='#b91c1c',weight='bold')
ax[2].text(1760,-470,'MW1',color='#b91c1c',weight='bold',ha='center',fontsize=8); ax[2].text(1930,-470,'MW2',color='#b91c1c',weight='bold',ha='center',fontsize=8)
ax[2].text(2300,-650,'IMAGER',color='#b91c1c',weight='bold',ha='center')
ax[1].text(1500,100,'stack-frame corridor (robot arm), 4.3 m long, connected through all 4 cabinets',fontsize=9,color='#1e3a8a',ha='center')
plt.tight_layout(); plt.savefig('/mnt/project-files/ccs10-separated/geometry/ccs10_layout_sections.png',dpi=90)
