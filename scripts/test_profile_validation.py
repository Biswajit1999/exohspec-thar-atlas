"""Synthetic deterministic checks for detector-profile analysis."""
import numpy as np
from profile_validation import X, FIT, shape, fit_model, heldout_error, moment

def image(kind,pars):
    result=np.full(X.shape,500.0)
    result[FIT]+=shape(pars,kind)
    return result

def test_gaussian_model_and_moments():
    p=image('Gaussian',[5000,.2,-.1,1.4,1.8,.37])
    q,ok=fit_model(p,'Gaussian')
    assert ok and heldout_error(q,p,'Gaussian')<1e-7
    f,w,g=moment(p,7)
    assert g and f>0 and abs(w-2.35482*np.sqrt((1.4**2+1.8**2)/2))<.025

def test_moffat_model_and_model_selection():
    p=image('Moffat',[5000,-.1,.1,3.1,2.1,.7,2.6])
    q,ok=fit_model(p,'Moffat')
    g,gok=fit_model(p,'Gaussian')
    assert ok and gok
    assert heldout_error(q,p,'Moffat')<1e-7
    assert heldout_error(g,p,'Gaussian')>1e-3

def test_flat_field_rejected():
    f,w,g=moment(np.full(X.shape,500.),5)
    assert not g and np.isnan(f) and np.isnan(w)

if __name__=='__main__':
    test_gaussian_model_and_moments()
    test_moffat_model_and_model_selection()
    test_flat_field_rejected()
    print('3 synthetic checks passed')
