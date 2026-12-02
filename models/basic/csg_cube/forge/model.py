"""Intersect a sphere and cube, then subtract three crossing bores."""

from forge import Axis, Box, Cylinder, Sphere

size_mm = 50
_sphere_radius_mm = size_mm / 1.5
_bore_radius_mm = size_mm / 3

body = Sphere(r=_sphere_radius_mm, name="CsgCube") & Box(
    size_mm, size_mm, size_mm
)

hole_x = Cylinder(r=_bore_radius_mm, h=size_mm, axis=Axis.X)
hole_y = Cylinder(r=_bore_radius_mm, h=size_mm, axis=Axis.Y)
hole_z = Cylinder(r=_bore_radius_mm, h=size_mm, axis=Axis.Z)

model = body - (hole_x + hole_y + hole_z)
