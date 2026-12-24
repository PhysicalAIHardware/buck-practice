import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import numpy as np, torch, pytest, rl, pdn

@pytest.fixture(scope="module")
def data(): return rl.Data([0,1,2])

def test_batch_cost_matches_reference(data):
    rng=np.random.default_rng(0)
    S=np.stack([rng.choice(np.flatnonzero(data.boards[i].free),8,replace=False) for i in range(3)])
    a=rl.batch_cost(data.Zf,torch.arange(3),torch.tensor(S),torch.arange(8).expand(3,8)).numpy()
    b=[pdn.cost(pdn.port_z(data.Zf[i].numpy(),S[i],pdn.CAP_SEQ)) for i in range(3)]
    assert np.allclose(a,b,rtol=1e-6)

def test_partial_placement_ignores_missing(data):
    s=torch.full((3,8),-1); s[:,0]=torch.tensor([int(np.flatnonzero(b.free)[3]) for b in data.boards])
    a=rl.batch_cost(data.Zf,torch.arange(3),s,torch.arange(8).expand(3,8)).numpy()
    b=[pdn.cost(pdn.port_z(data.Zf[i].numpy(),[int(s[i,0])],pdn.CAP_SEQ[:1])) for i in range(3)]
    assert np.allclose(a,b,rtol=1e-6)

@pytest.mark.parametrize("arm",["knowledge","physics"])
def test_shaping_telescopes(data,arm):
    """Shaped return = terminal return - Phi(s0): shaping cannot change the ranking of layouts."""
    g=torch.Generator().manual_seed(0); e=rl.Env(data,arm,16,g); e.reset(); p0=e.phi.clone(); tot=torch.zeros(16)
    for _ in range(8):
        a=torch.multinomial(e.valid().float(),1,generator=g)[:,0]; r,_=e.step(a); tot+=r
    assert torch.allclose(tot,-e.final_cost().float()-p0,atol=1e-5); assert e.inv.sum()==0

def test_unmasked_invalid_is_penalised(data):
    e=rl.Env(data,"std",4,torch.Generator().manual_seed(0)); e.reset()
    bad=(~e.valid()).float().argmax(1); r,_=e.step(bad); assert torch.allclose(r,torch.full((4,),-rl.INVALID_PENALTY))
