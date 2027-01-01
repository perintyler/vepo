"""Run encoded-history checks with key IDs ranked from a disposable graph."""
from historybranchraw_native_control import project
from historycoldpast_preview_control import trial


def run(where,build=False):
    order,_=project()
    print(sum(trial(order[i],order[(i+1)%5]) for i in range(5)),
          "projected key decisions")
