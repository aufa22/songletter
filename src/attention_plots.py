"""Render Songletter evaluation figures from the verified audit."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import PdfPages

OUT = Path(__file__).resolve().parents[1] / 'results/analisis'
D = json.loads((OUT/'stats.json').read_text())
NAMES = ['Senang','Sedih','Marah','Takut','Terkejut','Jijik','Netral','Cinta']
MODELS = ['BiLSTM','GRU']
NAVY, TEAL, RUST, LIGHT = '#132F46','#08766E','#B54823','#E0E9EC'
plt.rcParams.update({'text.color':NAVY,'xtick.color':NAVY,'ytick.color':NAVY,
                     'axes.spines.top':False,'axes.spines.right':False,
                     'axes.spines.left':False,'axes.edgecolor':LIGHT,'font.size':12})


def num(n):
    return f'{n:,}'.replace(',', '.')


def page(i,title,subtitle):
    f = plt.figure(figsize=(14,8),facecolor='#FCFBF7')
    f.text(.055,.93,f'S O N G L E T T E R     /     {i:02d}     •     EVALUASI ATTENTION',color=TEAL,weight='bold',size=11)
    f.text(.055,.848,title,size=26,weight='bold')
    f.text(.055,.793,subtitle,size=13)
    return f


def save(f,key,foot,pdf):
    f.text(.055,.048,foot,size=11,color='#445C70')
    f.savefig(OUT/(key+'.png'),dpi=165)
    pdf.savefig(f)
    plt.close(f)


def distribution(pdf):
    data = D['data']
    f = page(1,'Distribusi delapan label emosi','GoEmotions setelah pengelompokan label   /   54.263 teks asli, termasuk 5.397 teks dengan lebih dari satu emosi')
    ax=f.add_axes([.15,.14,.48,.58],facecolor='none')
    counts=data['total']['counts']
    order=np.argsort(counts)[::-1]
    for i,j in enumerate(order):
        ax.barh(i,counts[j],height=.57,color=TEAL if i<2 else NAVY)
        ax.text(counts[j]+260,i,num(counts[j]),va='center',weight='bold')
    ax.set(yticks=range(8),yticklabels=np.array(NAMES)[order],xticks=[],xlim=(0,23000))
    ax.invert_yaxis()
    ax.tick_params(length=0)
    f.text(.675,.67,'Pembagian data asli',size=16,weight='bold')
    for i,(name,key) in enumerate(zip(['Latih','Validasi','Uji'],['train','validation','test'])):
        f.text(.675,.594-.067*i,name,size=14)
        f.text(.925,.594-.067*i,num(data[key]['n']),ha='right',weight='bold',size=14)
    f.text(.675,.335,'+ 3.281 teks sintetis',size=16,weight='bold',color=RUST)
    f.text(.675,.215,'Hanya untuk pelatihan.\nTotal akhir 46.691 teks latih.\nValidasi dan uji tetap asli.',linespacing=1.6)
    save(f,'distribusi','Setiap batang menghitung teks yang memiliki label tersebut. Satu teks dapat terhitung pada beberapa batang.',pdf)


def loss(pdf):
    f=page(2,'Kedua model mencapai titik terbaik pada epoch 3','Weighted binary cross-entropy   /   Nilai lebih rendah menunjukkan kesalahan yang lebih kecil pada fungsi loss.')
    for i,name in enumerate(MODELS):
        ax=f.add_axes([.1+.47*i,.2,.365,.47],facecolor='none')
        h=np.array(D[name.lower()]['history'])
        x=np.arange(1,len(h)+1)
        ax.set_title(name+' Attention',size=16,weight='bold',color=NAVY,pad=16)
        ax.set(xlim=(.85,5.15),ylim=(.18,.51),xticks=x,xlabel='Epoch')
        ax.tick_params(length=0,pad=7)
        ax.grid(axis='y',color=LIGHT)
        ax.axvline(3,color=NAVY,ls=':',alpha=.5)
        for j,(c,label) in enumerate([(TEAL,'Latih'),(RUST,'Validasi')]):
            ax.plot(x,h[:,j],color=c,lw=3,marker='o',label=label)
        ax.text(3,.335,f'{h[2,1]:.4f}'.replace('.',','),ha='center',weight='bold',color=RUST)
        ax.legend(loc='upper right',frameon=False)
    save(f,'loss','Pada epoch 4 dan 5, loss latih terus turun sementara loss validasi naik. Early stopping mengembalikan bobot epoch 3.',pdf)


def confusion(pdf,i,name):
    f=page(i,'Confusion matrix multilabel  /  '+name,'5.427 teks per matriks   •   Baris menunjukkan label aktual. Kolom menunjukkan prediksi model.')
    for j,(label,mat) in enumerate(zip(NAMES,D[name.lower()]['matrix'])):
        x=.056+.23*(j%4)
        y=.465-.325*(j//4)
        f.text(x+.1,y+.235,label,ha='center',weight='bold',size=15)
        for k,s in enumerate(['Tidak','Ya']):
            f.text(x+.074+.081*k,y+.187,s,ha='center',size=10)
            f.text(x+.027,y+.132-.086*k,s,ha='right',va='center',size=10)
        for k,(code,n,c) in enumerate(zip(['TN','FP','FN','TP'],np.ravel(mat),
                                        [LIGHT,'#F6DCC9','#F6DCC9',TEAL])):
            a=x+.034+.081*(k%2)
            b=y+.006+.086*(1-k//2)
            f.add_artist(Rectangle((a,b),.08,.084,transform=f.transFigure,color=c,lw=0))
            f.text(a+.04,b+.042,code+'  '+num(n),ha='center',va='center',
                   color='white' if k==3 else NAVY,weight='bold',size=11)
    save(f,'matrix_'+name.lower(),'TN  absen dengan benar     •     FP  label berlebih     •     FN  label terlewat     •     TP  label terdeteksi dengan benar',pdf)


def compare(pdf):
    f=page(5,'Cinta memiliki F1 tertinggi pada kedua model','F1 per emosi pada data uji   /   Skor memperhitungkan label berlebih dan label yang terlewat.')
    ax=f.add_axes([.145,.145,.75,.59],facecolor='none')
    for i,name in enumerate(MODELS):
        tn,fp,fn,tp=np.array(D[name.lower()]['matrix']).reshape(8,4).T
        scores=200*tp/(2*tp+fp+fn)
        color=[NAVY,TEAL][i]
        bars=ax.barh(np.arange(8)+.36*(i-.5),scores,.31,color=color,label=name)
        ax.bar_label(bars,labels=[f'{s:.2f}%'.replace('.',',') for s in scores],padding=5,fontsize=10)
    ax.set(yticks=range(8),yticklabels=NAMES,xticks=[],xlim=(0,100))
    ax.invert_yaxis()
    ax.tick_params(length=0)
    ax.legend(frameon=False,loc='upper right')
    save(f,'f1','GRU unggul pada lima label. BiLSTM unggul pada Marah, Terkejut dan Jijik. Selisih tersebut berlaku pada pengujian ini.',pdf)


if __name__ == '__main__':
    with PdfPages(OUT/'Songletter.pdf') as pdf:
        distribution(pdf)
        loss(pdf)
        for i,name in enumerate(MODELS,3):
            confusion(pdf,i,name)
        compare(pdf)
