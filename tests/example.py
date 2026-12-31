# SPDX-License-Identifier: GPL-2.0-or-later
"""Save a real edited copy in a new directory. Optional faults affect other copies only."""
from pathlib import Path
import sys,argparse
if not __debug__:raise RuntimeError('Run without -O')
sys.dont_write_bytecode=True
K=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(K/'tests'))
from check import b,read,tick,test,digest,indicator,DIAL,FILES,REF,probe

def save(file):
    assert not file.exists()
    assert 'FINISHED'in b.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    assert file.is_file()
def produce(target):
    s,root=read(FILES)
    test(root,2,0.)
    tick(root,5,.75)
    test(root,5,.75)
    for o in b.context.selected_objects:o.select_set(False)
    root.select_set(True);b.context.view_layer.objects.active=root
    save(target)
    s,root=read(target)
    test(root,5,.75)
    print('PM COPY PASS stored and reopened Gear 5 Service 0.75')
def unhook(what):
    if what=='pointer':
        rotor=b.data.objects[DIAL]
        x=rotor.rotation_euler.z
        assert rotor.driver_remove('rotation_euler',2)
        rotor.rotation_euler.z=x
    elif what=='lights':
        lens=indicator(4);v=lens.default_value
        assert lens.driver_remove('default_value')
        lens.default_value=v
    elif what=='service':
        cup=b.data.objects['Vessel  |  Lift']
        x=cup.location.z
        assert cup.driver_remove('location',2)
        cup.location.z=x
    else:raise ValueError(what)
    b.context.view_layer.update()
def faults(valid):
    for key in ('pointer','lights','service'):
        s,root=read(valid);unhook(key)
        # Each faulty copy is deliberately made to look correct at the saved settings.
        test(root,5,.75)
        q=valid.parent/('fault-'+key+'.blend')
        save(q)
        s,root=read(q);test(root,5,.75)
        try:probe(s,root)
        except AssertionError as exc:
            if exc.args and isinstance(exc.args[0],tuple)and exc.args[0][0]==key:
                print('PM FAULT REJECTED',key,'static view passed, live control failed')
            else:raise
        else:raise AssertionError('A broken control escaped the test')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--to',type=Path,required=True)
    p.add_argument('--faults',action='store_true')
    if '--'not in sys.argv:raise SystemExit('Add -- --to NEW_DIRECTORY')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    out=args.to.resolve()
    assert not out.exists() and not out.is_relative_to(K)
    assert digest(FILES)==REF
    out.mkdir();dst=out/'answer.blend'
    produce(dst)
    code=digest(dst)
    if args.faults:faults(dst)
    assert digest(dst)==code and digest(FILES)==REF
    print('PM SOURCE PASS original unchanged')
if __name__=='__main__':main()
