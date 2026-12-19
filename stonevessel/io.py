import trimesh


def load_mesh(path):
    """Load an STL/PLY/OBJ scan as a single trimesh, with duplicate vertices merged."""
    m = trimesh.load(path, force="mesh", process=True)
    m.merge_vertices()
    m.remove_unreferenced_vertices()
    return m
