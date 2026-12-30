"""Cross-half detector-space profile validation. Private archive input, aggregate output only."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

Y,X=np.mgrid[-12:13,-12:13]
R=np.hypot(X,Y)
ANN=(R>=9)&(R<=11)
FIT=R<=7
XX=X[FIT]
YY=Y[FIT]

def background(p):
    b=np.median(p[...,ANN],axis=-1)
    s=1.4826*np.median(abs(p[...,ANN]-b[...,None]),axis=-1)
    return b,np.maximum(s,1.)

def shape(par, kind):
    amp,x,y,a,b,t=par[:6]
    u=(XX-x)*np.cos(t)+(YY-y)*np.sin(t)
    v=-(XX-x)*np.sin(t)+(YY-y)*np.cos(t)
    r2=(u/a)**2+(v/b)**2
    return amp*(np.exp(-.5*r2) if kind=="Gaussian" else (1+r2)**(-par[6]))

def fit_model(p,kind):
    bg,_=background(p)
    z=p[FIT]-bg
    peak=max(z.max(),1)
    init=[1,0,0,1.7,1.7,0]
    lo=[0,-2,-2,.45,.45,-np.pi]
    hi=[3,2,2,7,7,np.pi]
    if kind=="Moffat":
        init += [2.5]
        lo += [1.05]
        hi += [15]
    fits=[]
    for theta in (0., np.pi/4, -np.pi/4):
        start=init.copy()
        start[5]=theta
        start[3:5]=[1.5,2.2] if kind=="Gaussian" else [2.5,3.5]
        fits.append(least_squares(lambda q:shape(q,kind)-z/peak,start,bounds=(lo,hi),max_nfev=150))
    # Use the best converged training fit only; no held-out data affects selection.
    fit=min((f for f in fits if f.success),key=lambda f:f.cost,default=min(fits,key=lambda f:f.cost))
    return fit.x,fit.success

def heldout_error(par,p,kind):
    bg,_=background(p)
    z=p[FIT]-bg
    y=shape(par,kind)
    A=np.column_stack((y,np.ones_like(y)))
    coeff=np.linalg.lstsq(A,z,rcond=None)[0]
    return np.sqrt(np.mean((A@coeff-z)**2))/max(z.max(),1)

def moment(p,r):
    bg,noise=background(p)
    # Signed moments avoid upward noise bias from clipping negative samples.
    m=R<=r
    z=p[...,m]-bg[...,None]
    flux=z.sum(-1)
    with np.errstate(invalid="ignore",divide="ignore"):
        cx=(z*X[m]).sum(-1)/flux
        cy=(z*Y[m]).sum(-1)/flux
        vx=(z*(X[m]-cx[...,None])**2).sum(-1)/flux
        vy=(z*(Y[m]-cy[...,None])**2).sum(-1)/flux
        cv=(z*(X[m]-cx[...,None])*(Y[m]-cy[...,None])).sum(-1)/flux
        width=2.35482*np.sqrt((vx+vy)/2)
        peak=p[...,R<=3].max(-1)-bg
        good=(flux>0)&(peak>=100)&(peak/noise>=20)&(p.max(axis=(-1,-2))<60000)&(vx>0)&(vy>0)&(vx*vy>cv**2)&(abs(cx)<2)&(abs(cy)<2)
    return np.where(good,flux,np.nan),np.where(good,width,np.nan),good

def summarize(x):
    x=np.asarray(x)
    x=x[np.isfinite(x)]
    return {"n":len(x),"median":float(np.median(x)),"p16":float(np.quantile(x,.16)),"p84":float(np.quantile(x,.84))} if len(x) else {"n":0}

def main(root,out):
    import pandas as pd

    out.mkdir(parents=True,exist_ok=True)
    c=pd.read_csv(root/'catalogues/master_emission_candidates.csv')
    z=np.load(root/'patches/master_profile_library.npz',allow_pickle=False)
    n=np.load(root/'patches/native_temporal_profiles.npz',allow_pickle=False)
    assert np.array_equal(z['feature_id'],n['feature_id'])
    assert len(np.unique(z['feature_id']))==len(z['feature_id'])
    patches=n['patches'].astype(float)
    a=z['half_A'].astype(float)
    b=z['half_B'].astype(float)
    d=cKDTree(c[['x','y']]).query(np.column_stack([z['x'],z['y']]),k=2)[0]
    assert np.allclose(d[:,0],0)
    f5,w5,g5=moment(patches,5)
    f7,w7,g7=moment(patches,7)
    # Fixed cohort, every native epoch passes both aperture quality gates.
    keep=(d[:,1]>=12)&g5.all(axis=0)&g7.all(axis=0)
    idx=np.flatnonzero(keep)
    # Additional broader stack-qualified cohort, independent of native moment completeness.
    stack_keep=(d[:,1]>=12)&moment(a,5)[2]&moment(b,5)[2]&moment(a,7)[2]&moment(b,7)[2]
    model_idx=np.union1d(idx,np.flatnonzero(stack_keep))
    errors=[]
    for i in model_idx:
        vals=[]
        for kind in ['Gaussian','Moffat']:
            pa,ga=fit_model(a[i],kind)
            pb,gb=fit_model(b[i],kind)
            vals.append((heldout_error(pa,b[i],kind)+heldout_error(pb,a[i],kind))/2 if ga and gb else np.nan)
        errors.append(vals)
    all_e=np.asarray(errors)
    ok=np.isfinite(all_e).all(axis=1)
    subset=ok&np.isin(model_idx,idx)
    e=all_e[subset]
    idx=model_idx[subset]
    broad=all_e[ok&stack_keep[model_idx]]
    broad_diff=100*(1-broad[:,1]/broad[:,0])
    # Registration-free sensitivity check: temporal half medians of native pixels.
    # This is not independent of the registered stack (same experiment, partly shared frames).
    na=np.median(patches[:len(patches)//2,idx],axis=0)
    nb=np.median(patches[len(patches)//2:,idx],axis=0)
    native_errors=[]
    for aa,bb in zip(na,nb):
        vals=[]
        for kind in ["Gaussian","Moffat"]:
            pa,ga=fit_model(aa,kind)
            pb,gb=fit_model(bb,kind)
            vals.append((heldout_error(pa,bb,kind)+heldout_error(pb,aa,kind))/2 if ga and gb else np.nan)
        native_errors.append(vals)
    ne=np.asarray(native_errors)
    ne=ne[np.isfinite(ne).all(axis=1)]
    nd=100*(1-ne[:,1]/ne[:,0])
    # Common multiplicative trend using disjoint feature groups, avoiding self-normalization.
    flux=f5[:,idx]
    w=w5[:,idx]
    w_alt=w7[:,idx]
    relative=flux/np.median(flux,axis=0)
    groups=np.arange(len(idx))%2
    normalized=relative.copy()
    for group in [0,1]:
        normalized[:,groups==group]/=np.median(relative[:,groups!=group],axis=1)[:,None]
    def cv(t):
        return 100*np.std(t,axis=0,ddof=1)/np.mean(t,axis=0)

    win=e[:,1]<e[:,0]
    # Descriptive bootstrap over measured candidate features; not independent-run uncertainty.
    rng=np.random.default_rng(729)
    diff=100*(1-e[:,1]/e[:,0])
    boot=np.median(rng.choice(diff,(4000,len(diff)),replace=True),axis=1)
    results={"candidate_count":len(c),"preserved_patches":len(z['feature_id']),"native_epochs":len(patches),
        "isolated_candidates":int((d[:,1]>=12).sum()),"native_quality_pass":int(keep.sum()),"paired_model_success":len(idx),
        "stack_quality_pass":int(stack_keep.sum()),
        "stack_paired_model_success":len(broad),
        "cohort_overlap":int(np.sum(stack_keep[idx])),
        "native_unregistered_median_half_model_success":len(ne),
        "native_unregistered_gaussian_normalized_rmse_percent":summarize(100*ne[:,0]),
        "native_unregistered_moffat_normalized_rmse_percent":summarize(100*ne[:,1]),
        "native_unregistered_moffat_lower_error_fraction":float(np.mean(ne[:,1]<ne[:,0])),
        "native_unregistered_paired_relative_improvement_percent":summarize(nd),
        "stack_gaussian_normalized_rmse_percent":summarize(100*broad[:,0]),
        "stack_moffat_normalized_rmse_percent":summarize(100*broad[:,1]),
        "stack_moffat_lower_error_fraction":float(np.mean(broad[:,1]<broad[:,0])),
        "stack_paired_relative_improvement_percent":summarize(broad_diff),
        "gaussian_normalized_rmse_percent":summarize(100*e[:,0]),"moffat_normalized_rmse_percent":summarize(100*e[:,1]),
        "moffat_lower_error_fraction":float(win.mean()),"paired_relative_improvement_percent":summarize(diff),
        "feature_resampling_median_improvement_interval":np.quantile(boot,[.025,.975]).tolist(),
        "native_width_r5_px":summarize(np.median(w,axis=0)), "native_width_r7_px":summarize(np.median(w_alt,axis=0)),
        "width_aperture_relative_change_percent":summarize(100*(np.median(w_alt,axis=0)/np.median(w,axis=0)-1)),
        "width_cv_r5_percent":summarize(cv(w)),"width_cv_r7_percent":summarize(cv(w_alt)),
        "flux_cv_raw_percent":summarize(cv(flux)),"flux_cv_disjoint_normalized_percent":summarize(cv(normalized)),
        "width_cv_rank_r5_r7_spearman":float(spearmanr(cv(w),cv(w_alt)).statistic),
        "scope":"Selected uncalibrated detector-space features; no wavelength, species, resolution or independent-run claims."}
    (out/'summary.json').write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    fig,axs=plt.subplots(2,2,figsize=(10,8),layout='constrained')
    ax=axs[0,0]
    ax.scatter(100*broad[:,0],100*broad[:,1],s=10,alpha=.2,c='0.4')
    ax.scatter(100*e[:,0],100*e[:,1],s=13,alpha=.7,c='#176c83')
    lo=100*min(e.min(),broad.min())
    hi=100*max(e.max(),broad.max())
    ax.plot([lo,hi],[lo,hi],color='0.35',ls='--')
    ax.set(xlabel='Gaussian held-out RMSE (% of peak)',ylabel='Moffat held-out RMSE (% of peak)',xscale='log',yscale='log',title='A  Cross-half model comparison')
    ax=axs[0,1]
    ax.hist(broad_diff,bins=25,color='#176c83',alpha=.8,label=f"Stack cohort (n={len(broad)})")
    ax.hist(diff,bins=15,histtype="step",linewidth=1.8,color="#db8a20",label=f"Native cohort (n={len(diff)})")
    ax.legend(fontsize=8)
    ax.axvline(0,color='0.3',ls='--')
    ax.set(xlabel='Paired error reduction with Moffat (%)',ylabel='Features',title='B  Model improvement distribution')
    ax=axs[1,0]
    ax.scatter(np.median(w,axis=0),np.median(w_alt,axis=0),s=13,alpha=.7,c='#176c83')
    lo=min(w.min(),w_alt.min())
    hi=max(w.max(),w_alt.max())
    ax.plot([lo,hi],[lo,hi],ls='--',color='0.35')
    ax.set(xlabel='Radius 5 equivalent moment FWHM (px)',ylabel='Radius 7 equivalent moment FWHM (px)',title='C  Native aperture sensitivity')
    ax=axs[1,1]
    ax.boxplot([cv(flux),cv(normalized)],labels=['Raw','Disjoint normalized'],showfliers=False)
    ax.set(ylabel='Temporal flux CV (%)',title='D  Ensemble intensity normalization')
    fig.suptitle(f'ThAr profile validation | {len(idx)} quality-selected features, {len(patches)} native epochs')
    fig.savefig(out/'profile_validation.png',dpi=170)
    plt.close(fig)
    print(json.dumps(results,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('archive_dir',type=Path)
    p.add_argument('output_dir',type=Path)
    a=p.parse_args()
    main(a.archive_dir,a.output_dir)
