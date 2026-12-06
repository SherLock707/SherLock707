"""Regenerate every asset from one fetch of the profile data (or a saved copy: build.py data.json)."""
import json
import sys

import gen_banner
import gen_fetch
import gen_net
import gen_route
from common import write
from data import load

if __name__ == "__main__":
    d = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else load()
    for name, svg in (("fetch.svg", gen_fetch.build(d)), ("route.svg", gen_route.build(d)), ("net.svg", gen_net.build()),
                      ("banner.svg", gen_banner.build())):
        print(write(name, svg))
