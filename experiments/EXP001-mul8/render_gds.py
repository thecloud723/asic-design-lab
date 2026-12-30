from pathlib import Path
import klayout.db as db
import klayout.lay as lay
here = Path(__file__).resolve().parent
root = here.parent.parent
p = root/'platforms/asap7'
res = here/'results'
tech = db.Technology()
tech.load(str(p/'KLayout/asap7.lyt'))
opts=tech.load_layout_options
opts.lefdef_config.lef_files=[str(p/'lef/asap7_tech_1x_201209.lef'),str(p/'lef/asap7sc7p5t_28_R_1x_220121a.lef')]
l=db.Layout()
l.read(str(res/'routed.def'),opts)
top=l.cell('mul8')
assert top is not None
for c in l.each_cell():
    if c.cell_index()!=top.cell_index() and not c.name.startswith('VIA_') and not c.name.endswith('_DEF_FILL'):
        c.clear()
l.read(str(p/'gds/asap7sc7p5t_28_R_220121a.gds'))
out=db.Layout()
out.dbu=l.dbu
q=out.create_cell('mul8')
q.copy_tree(l.cell('mul8'))
missing=[c.name for c in out.each_cell() if c.is_empty()]
assert not missing,missing
orphans=[c.name for c in out.each_cell() if c.name!='mul8' and c.parent_cells()==0]
assert not orphans,orphans
out.write(str(res/'mul8.gds'))
print('gds top',q.name,'cells',out.cells(),'bbox_um',q.dbbox(),'dbu',out.dbu)
# Headless KLayout renderer from actual assembled GDS.
view=lay.LayoutView()
view.load_layout(str(res/'mul8.gds'),0)
view.max_hier()
view.zoom_fit()
view.save_image(str(res/'mul8-layout.png'),1800,1800)
print('rendered',res/'mul8-layout.png')
