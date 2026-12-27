# Extract — solution

```
rectf26{48.8583_N_2.2945_E}
```

## 1. Filter by tag, not by name

```python
towers = [e for e in data["elements"]
          if e["tags"].get("building") == "tower"
          and e["tags"].get("tourism") == "attraction"]
```

One match: way `5013364` — the Eiffel Tower footprint, 129 nodes.

## 2. Centre of the footprint

Overpass includes a `bounds` object per way. The centre of that box is the
customary "location" of a building, and it agrees with the visual centre of the
outline for any convex footprint:

```
lat = (minlat + maxlat) / 2 = 48.85826
lon = (minlon + maxlon) / 2 =  2.29450
```

```
rectf26{48.8583_N_2.2945_E}
```

For a concave shape you would take the area centroid (shoelace formula) rather
than the box centre; both are "correct", and the brief says which it wants.

## 3. Why tag-based geolocation matters

This is how most *automated* geolocation works: not by recognising a picture,
but by querying map data. A photo shows a blue sign and a bench; OSM has
`amenity=bench`, `highway=footway`, `surface=asphalt` and a name. Matching the
combination narrows a city block to a handful of candidates in one query.

The same technique answers "what is this building", "which way does this road
go", "how far is the river" — and it is the part of geosint that is a data
problem rather than a perception problem.

## 4. Reproducing

```bash
python3 solution/solve.py
```

The extract is a committed subset of a real Overpass query, so it works
offline; it is distributed under ODbL and carries its attribution in the file.

## References

* OpenStreetMap, *Overpass API* query language:
  <https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL>
* OSM tag documentation, `building=tower`, `tourism=attraction`:
  <https://wiki.openstreetmap.org/wiki/Key:building>
* ODbL 1.0 licence text: <https://opendatacommons.org/licenses/odbl/1-0/>
* Bellingcat, *OpenStreetMap for geolocation*:
  <https://www.bellingcat.com/resources/how-tos/2018/02/22/using-openstreetmap-to-geolocate-images/>
