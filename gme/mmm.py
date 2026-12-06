"""Real Meridian SDK bridge for independently constructed InputData."""
def fit(input_data,model_spec=None,*,chains=2,adapt=200,burn=200,keep=200):
    from meridian.model import model,spec
    for n in (chains,adapt,burn,keep):
        if type(n) is not int or n<1:raise ValueError("positive sampler sizes required")
    if chains>4 or max(adapt,burn,keep)>2000:raise ValueError("sampler budget")
    mmm=model.Meridian(input_data=input_data,model_spec=model_spec or spec.ModelSpec())
    mmm.sample_prior(100)
    mmm.sample_posterior(n_chains=chains,n_adapt=adapt,n_burnin=burn,n_keep=keep)
    return mmm
