"""Figures used by both the notebook and the project README."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

NAVY = "#142f45"
TEAL = "#007d76"
GOLD = "#c15828"


def profile(frame):
    fig = plt.figure(figsize=(11, 7.2), facecolor="white")
    a, b = fig.subplots(2, 1, gridspec_kw={"height_ratios":[1.45,1]})
    fig.subplots_adjust(left=.11, right=.965, top=.83, bottom=.12, hspace=.53)
    fig.text(.045,.936,"When does the plant draw the most power?",fontsize=20,weight="bold",color=NAVY)
    fig.text(.045,.887,"Gwangyang steel plant    /    2018    /    Mean demand by interval start, local time",fontsize=11,color="#52697b")
    for kind, color in [("Weekday",TEAL),("Weekend",GOLD)]:
        part=frame[frame.WeekStatus.eq(kind)]
        times=part.interval_start.dt
        y=part.groupby(times.hour*4+times.minute//15).demand_kw.mean()
        a.stairs(y, np.arange(97)/4, color=color,label=kind,lw=2.3,baseline=None)
    a.set(ylabel="Demand (kW)", xlim=(0,24), ylim=(0,360), xticks=range(0,25,2))
    a.grid(axis="y", color="#e2e9eb")
    a.legend(frameon=False,loc="upper left")
    a.set_axisbelow(True)
    z=frame.groupby([frame.interval_start.dt.dayofweek,frame.hour]).demand_kw.mean().unstack()
    palette=LinearSegmentedColormap.from_list("plant",["#edf6f4","#68c5b3","#087f7d","#153558"])
    im=b.imshow(z, cmap=palette, aspect="auto", vmin=0, vmax=300,extent=[0,24,6.5,-.5])
    b.set(yticks=range(7),yticklabels="Mon Tue Wed Thu Fri Sat Sun".split(),xticks=range(0,25,2))
    b.set_title("Hourly mean by day of week",loc="left",pad=10,fontweight="bold",color=NAVY)
    cb=fig.colorbar(im,cax=fig.add_axes([.751,.399,.214,.012]),orientation="horizontal",ticks=[0,100,200,300])
    cb.ax.tick_params(labelsize=8, length=0,pad=2)
    cb.outline.set_visible(False)
    cb.ax.set_xticklabels(["0","100","200","300 kW"])
    for axis in (a,b):
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, colors=NAVY, labelsize=9,pad=6)
    fig.text(.045,.032,"Source   UCI Steel Industry Energy Consumption   /   35,040 quarter-hours   /   CC BY 4.0",color="#52697b",fontsize=9)
    return fig


def forecast_plot(pred):
    fig,ax=plt.subplots(figsize=(11,3.9))
    p=pred.loc["2018-11-22"]
    for col, label, color in [("actual_kw","Measured interval average",NAVY),("boosting","Boosting",TEAL),("ridge","Ridge",GOLD)]:
        ax.plot(np.arange(len(p))/4,p[col],label=label,color=color,lw=1.9)
    ax.set(xlim=(0,24),xticks=range(0,25,2),xlabel="Interval start (hour)",ylabel="kW")
    ax.set_title("22 November 2018   /   Annual peak day",loc="left",fontweight="bold",color=NAVY,pad=12)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y",color="#e2e9eb")
    ax.legend(frameon=False,loc="upper right")
    fig.tight_layout()
    return fig
