# Milestone 1 real-data sample

This sample uses cadastral data from Instituto Geográfico Agustín Codazzi
(IGAC) for Pasto, Colombia (municipality code `52001`). The source is the
August 31, 2026 release, saved locally in run
`20261109T062536Z-9fp_q80e`.

- `land.json` contains three parcels from `U_TERRENO` (layer 7).
- `buildings.json` contains all six saved building features that match those
  parcels, from `U_CONSTRUCCION` (layer 3).

Match each building's `TERRENO_CODIGO` to the land `CODIGO`. Keep both
codes as text. The three parcels were selected to show one, two, and three
building matches. The files preserve the original attributes, geometry,
field definitions, and spatial reference.

## Source, license, and attribution

**Data source:** Instituto Geográfico Agustín Codazzi (IGAC), *Base Catastral
Pública del Gestor IGAC 08-2026*, cutoff August 31, 2026. This sample uses
Pasto, Colombia urban land `U_TERRENO` (layer 7) and urban buildings
`U_CONSTRUCCION` (layer 3). Copyright credit: IGAC.

- [Original IGAC service](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer)
- [Land layer 7](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer/7)
- [Building layer 3](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer/3)
- [Exact publisher item and license evidence](https://www.arcgis.com/sharing/rest/content/items/a55304e6ce4a47fb97f988ac321f1440?f=pjson)

**License:** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
as explicitly stated in the exact publisher item's `licenseInfo`; verified
November 30, 2026. Follow the
[legal terms](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en),
retain applicable notices, credit IGAC, link the source and license, and
identify changes. Share adaptations under the applicable ShareAlike terms
without adding restrictions contrary to the license.

**Project changes:** Antonia Henao selected three parcels and their six matching
building records from the saved run. Original feature attributes, geometry,
field definitions, and spatial reference are preserved. The sample and its
data adaptations follow CC BY-SA 4.0. This notice does not relicense independent
application code or dependencies.

The previously reported national-portal CC BY 4.0 label remains an unexplained
discrepancy. This project follows the exact publisher item's explicit terms;
it does not claim the portals were corrected or the licenses are equivalent.

## Privacy and data limitations

IGAC does not endorse this student project. Data is provided without warranties,
and the cutoff does not establish current property conditions. Cadastral codes
and precise polygon locations remain present; this sample is not anonymous.
No owner names, identity-document fields, contact details, credentials, or
private machinery/business records were found in the reviewed sample. This
inspection does not establish that linkage to other information is impossible.

Keep private worker, customer, machinery, and job records separate. This limited
Pasto sample does not establish Manizales coverage, vacancy, occupancy, safety,
maintenance requirements, or business time savings.

[IGAC service directory](https://services2.arcgis.com/RVvWzU3lgJISqdke/ArcGIS/rest/services/CATASTRO_PUBLICO_31082026/FeatureServer)
· [Project data dictionary](../../docs/data_dictionary.md)
