"""Generate the course's reference charts from real model outputs (no GUI)."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from logistic import dataset, train, sigmoid
from optimize import trajectory, objective
from attention import example
from diffusion import Diffusion, heart

def main(out=Path("output")):
    out.mkdir(exist_ok=True,parents=True)
    plt.rcParams.update({"figure.facecolor":"#101c2a","axes.facecolor":"#101c2a",
        "text.color":"#e9e0d1","axes.labelcolor":"#e9e0d1","xtick.color":"#a9bbca",
        "ytick.color":"#a9bbca","axes.edgecolor":"#40556a","font.size":10})
    fig,axs=plt.subplots(2,3,figsize=(12,7),layout="constrained")
    ax=axs[0,0]
    X,y=dataset(); w,b,h=train(X[:240],y[:240])
    ax.scatter(*X[y==0].T,s=8,c="#ffca7b",alpha=.75); ax.scatter(*X[y==1].T,s=8,c="#59dfd6",alpha=.75)
    xx=np.linspace(-3,3); ax.plot(xx,(-b-w[0]*xx)/w[1],c="#ff5c8a"); ax.set_title("Logistic decision boundary")
    accuracy=float(np.mean((sigmoid(X[240:]@w+b)>=.5)==y[240:]))
    ax=axs[0,1]
    a,bg=np.meshgrid(np.linspace(-4,4,100),np.linspace(-3,3,100))
    ax.contour(a,bg,.5*(a*a+12*bg*bg),levels=[.5,2,5,10,20,40],colors="#496276")
    for method,c in zip(("gd","momentum","adam"),("#ffca7b","#baa5ff","#59dfd6")):
        p=trajectory(method); ax.plot(*p.T,label=method,c=c)
    ax.legend(labelcolor="#101c2a",facecolor="#e9e0d1"); ax.set_title("Three optimization paths")
    ax=axs[0,2]; ax.axis("off"); ax.set_title("Reverse-mode derivatives")
    ax.text(.5,.72,"w = 3, x = 2, b = 1",ha="center",transform=ax.transAxes)
    ax.text(.5,.5,"z = 7  →  L = 49",fontsize=17,ha="center",transform=ax.transAxes,color="#59dfd6")
    ax.text(.5,.27,"∂L/∂w = 28   ∂L/∂x = 42\n∂L/∂b = 14",ha="center",transform=ax.transAxes,color="#ffca7b")
    m,words,initial,final=example(); ids=np.array([[words.index(w) for w in "i love data science".split()]])
    _,cache=m.forward(ids); weights=cache[4][0]
    ax=axs[1,0]
    ax.imshow(weights,vmin=0,vmax=1,cmap="viridis")
    ax.set_xticks(range(4),["i","love","data","science"]); ax.set_yticks(range(4),["i","love","data","science"])
    for i in range(4):
        for j in range(4): ax.text(j,i,f"{weights[i,j]:.2f}" if j<=i else "×",ha="center",va="center",color="white",fontsize=9)
    ax.set_title("Trained causal attention")
    model=Diffusion(); history=model.train(steps=12000)
    samples=model.sample(1200)
    ax=axs[1,1]; truth=heart(1200,np.random.default_rng(90))
    ax.scatter(*truth.T,s=4,c="#ff5c8a",alpha=.6); ax.set_title("Training distribution"); ax.set_aspect("equal"); ax.set_xlim(-2,2); ax.set_ylim(-2,2)
    ax=axs[1,2]; ax.scatter(*samples.T,s=4,c="#59dfd6",alpha=.6); ax.set_title("Learned reverse-process samples"); ax.set_aspect("equal"); ax.set_xlim(-2,2); ax.set_ylim(-2,2)
    fig.savefig(out/"results.png",dpi=140)
    # Compact SVG: text remains selectable; rasterize only point-heavy artists? SVG source stays plain text.
    fig.savefig(out/"results.svg"); plt.close(fig)
    compact_chart(out/"reference.svg", X, y, w, b, weights, truth, samples)
    metrics={"logistic":{"initial_loss":float(h[0]),"last_loss":float(h[-1]),"held_out_accuracy":accuracy},
             "optimizer":{k:float(objective(trajectory(k)[-1])) for k in ("gd","momentum","adam")},
             "decoder":{"initial_cross_entropy":initial,"last_batch_cross_entropy":final,"generated":" ".join(words[i] for i in m.generate([0]))},
             "diffusion":{"steps":12000,"initial_100_mean_mse":float(history[:100].mean()),"final_100_mean_mse":float(history[-100:].mean()),"generated_count":len(samples),"finite":bool(np.isfinite(samples).all())}}
    (out/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    print(json.dumps(metrics,indent=2))

def compact_chart(path,X,y,w,b,weights,truth,samples):
    """Small SVG for GitHub Pages from exactly the same model results."""
    pieces=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 930" role="img" aria-labelledby="title desc">',
    '<title id="title">Five projects: measured results</title><desc id="desc">Classifier boundary, optimization paths, exact derivatives, causal attention weights, training heart and generated heart.</desc>',
    '<rect width="840" height="930" rx="18" fill="#101c2a"/>']
    def label(x,y,t,size=18,c="#e9e0d1"):
        pieces.append(f'<text x="{x}" y="{y}" font-family="system-ui,sans-serif" font-size="{size}" fill="{c}">{t}</text>')
    def panel(x,y,title):
        pieces.append(f'<rect x="{x}" y="{y}" width="390" height="280" rx="10" fill="#142537" stroke="#43596b"/>')
        label(x+16,y+27,title)
    def points(arr,x,y,xlim,ylim,c):
        # Draw each measured point with a tiny rounded stroke, no smoothing.
        coords=[(x+20+(a-xlim[0])*350/(xlim[1]-xlim[0]),y+252-(b-ylim[0])*200/(ylim[1]-ylim[0]))
                for a,b in arr if xlim[0]<=a<=xlim[1] and ylim[0]<=b<=ylim[1]]
        d=''.join(f'M{a:.1f},{b:.1f}h.1' for a,b in coords)
        pieces.append(f'<path d="{d}" stroke="{c}" stroke-width="4" stroke-linecap="round" opacity=".7" fill="none"/>')
    def line(arr,x,y,xlim,ylim,c):
        d=' '.join(f'{x+20+(a-xlim[0])*350/(xlim[1]-xlim[0]):.1f},{y+252-(b-ylim[0])*200/(ylim[1]-ylim[0]):.1f}' for a,b in arr)
        pieces.append(f'<polyline points="{d}" stroke="{c}" stroke-width="2.5" fill="none"/>')
    panel(20,20,"Logistic decision boundary")
    points(X[y==0],20,20,(-4,4),(-4,4),"#ffca7b"); points(X[y==1],20,20,(-4,4),(-4,4),"#59dfd6")
    xx=np.linspace(-3.5,3.5,40); line(np.column_stack((xx,(-b-w[0]*xx)/w[1])),20,20,(-4,4),(-4,4),"#ff5c8a")
    panel(430,20,"Optimization trajectories")
    for method,c in zip(("gd","momentum","adam"),("#ffca7b","#baa5ff","#59dfd6")):
        line(trajectory(method),430,20,(-4,4),(-3,3),c)
    label(450,65,"GD • momentum • Adam",14,"#ffca7b")
    panel(20,325,"Autograd: exact derivatives")
    label(40,409,"w = 3, x = 2, b = 1")
    label(40,455,"z = 7 → L = 49",27,"#59dfd6")
    label(40,510,"∂L/∂w = 28   ∂L/∂x = 42",20)
    label(40,550,"∂L/∂b = 14",20)
    panel(430,325,"Trained causal attention")
    for i in range(4):
        for j in range(4):
            q=weights[i,j]; color=f"#{int(25+50*q):02x}{int(42+150*q):02x}{int(55+130*q):02x}"
            pieces.append(f'<rect x="{492+j*62}" y="{380+i*49}" width="59" height="46" rx="4" fill="{color}"/>')
            label(501+j*62,409+i*49,f"{q:.2f}" if j<=i else "×",16)
    panel(20,630,"Heart: training distribution")
    points(truth[::2],20,630,(-3.5,3.5),(-2,2),"#ff5c8a")
    panel(430,630,"Generated from fresh noise")
    points(samples[::2],430,630,(-3.5,3.5),(-2,2),"#59dfd6")
    pieces.append('</svg>'); path.write_text(''.join(pieces),encoding="utf-8")

if __name__=="__main__": main()
