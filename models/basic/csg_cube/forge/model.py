"""Intersect a sphere and cube, then subtract three crossing bores."""

from forge import Axis, Box, Cylinder, Sphere

size = 50
_bore_diameter = size / 1.5

body = Sphere(r=size / 1.5, name="CsgCube") & Box(size, size, size)
hole_x = Cylinder(d=_bore_diameter, h=size, axis=Axis.X)
hole_y = Cylinder(d=_bore_diameter, h=size, axis=Axis.Y)
hole_z = Cylinder(d=_bore_diameter, h=size, axis=Axis.Z)

model = body - (hole_x + hole_y + hole_z)
