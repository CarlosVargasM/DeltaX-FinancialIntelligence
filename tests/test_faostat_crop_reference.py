import unittest
from scripts.faostat_crop_reference import extract
class CropReference(unittest.TestCase):
    def test_pair(self):
        base={'Area':'El Salvador','Area Code (M49)':"'222",'Item Code':'656','Item':'Coffee, green','Year':'2024','Flag':'A'}
        rows=[dict(base,Element='Area harvested',Unit='ha',Value='100'),dict(base,Element='Production',Unit='t',Value='25'),
              dict(base,Element='Yield',Unit='kg/ha',Value='250')]
        c=extract(rows,{'El Salvador'})['222']['items']['656']['observations'][0]
        self.assertEqual(c['production_t']/c['harvested_area_ha'],.25)
    def test_incompatible_units_not_used(self):
        base={'Area':'El Salvador','Area Code (M49)':'222','Item Code':'1','Item':'Test','Year':'2024','Flag':'A'}
        self.assertEqual(extract([dict(base,Element='Area harvested',Unit='ha',Value='100'),dict(base,Element='Production',Unit='kg',Value='25')],{'El Salvador'}),{})
