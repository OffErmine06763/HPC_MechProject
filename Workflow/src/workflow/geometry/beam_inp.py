
from pathlib import Path


def generate_beam_inp(
    output_path: Path,
    nx: int = 4,
    ny: int = 4,
    nz: int = 24,
    width: float = 20.0,
    depth: float = 20.0,
    height: float = 48.0,
    young_modulus: float = 210e9,
    poisson_ratio: float = 0.3,
):
    """
    Generate a CalculiX input file for a rectangular
    3D steel beam/building.

    Dimensions are expressed in SI units:
        Length: m
        Force: N
        Stress: Pa
    """

    lines = []

    def add(text=""):
        lines.append(text)

    # --------------------------------------------------
    # Nodes
    # --------------------------------------------------

    add("*NODE")

    node_id = 1

    for k in range(nz + 1):
        z = height * k / nz

        for j in range(ny + 1):
            y = -depth / 2 + depth * j / ny

            for i in range(nx + 1):
                x = -width / 2 + width * i / nx

                add(f"{node_id}, {x:.8f}, {y:.8f}, {z:.8f}")
                node_id += 1

    # Node numbering:
    # node_id(i,j,k) = k*(ny+1)*(nx+1) + j*(nx+1) + i + 1

    def nid(i, j, k):
        return k * (ny + 1) * (nx + 1) + j * (nx + 1) + i + 1

    # --------------------------------------------------
    # Elements
    # --------------------------------------------------

    add()
    add("*ELEMENT, TYPE=C3D8R, ELSET=ALL_ELEMENTS")

    element_id = 1

    for k in range(nz):
        for j in range(ny):
            for i in range(nx):

                n1 = nid(i,     j,     k)
                n2 = nid(i + 1, j,     k)
                n3 = nid(i + 1, j + 1, k)
                n4 = nid(i,     j + 1, k)

                n5 = nid(i,     j,     k + 1)
                n6 = nid(i + 1, j,     k + 1)
                n7 = nid(i + 1, j + 1, k + 1)
                n8 = nid(i,     j + 1, k + 1)

                add(
                    f"{element_id}, "
                    f"{n1}, {n2}, {n3}, {n4}, "
                    f"{n5}, {n6}, {n7}, {n8}"
                )

                element_id += 1

    # --------------------------------------------------
    # Node sets
    # --------------------------------------------------

    base_nodes = []
    top_nodes = []

    for k in range(nz + 1):
        for j in range(ny + 1):
            for i in range(nx + 1):
                node = nid(i, j, k)

                if k == 0:
                    base_nodes.append(node)

                if k == nz:
                    top_nodes.append(node)

    def write_set(name, values):
        add()
        add(f"*NSET, NSET={name}")

        for start in range(0, len(values), 16):
            add(", ".join(map(str, values[start:start + 16])))

    write_set("BASE", base_nodes)
    write_set("TOP", top_nodes)

    # --------------------------------------------------
    # Material
    # --------------------------------------------------

    add()
    add("*MATERIAL, NAME=STEEL")
    add("*ELASTIC")
    add(f"{young_modulus}, {poisson_ratio}")

    add()
    add("*SOLID SECTION, ELSET=ALL_ELEMENTS, MATERIAL=STEEL")

    # --------------------------------------------------
    # Boundary conditions
    # --------------------------------------------------

    add()
    add("*BOUNDARY")
    add("BASE, 1, 3")

    # --------------------------------------------------
    # Analysis
    # --------------------------------------------------

    add()
    add("*STEP")
    add("*STATIC")
    add("0.1, 1.0")

    # Request nodal displacements
    add()
    add("*NODE FILE")
    add("U")

    # Request element stresses
    add()
    add("*EL FILE")
    add("S, E")

    add()
    add("*END STEP")

    # --------------------------------------------------
    # Write file
    # --------------------------------------------------

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text("\n".join(lines) + "\n")

    print(f"Generated: {output_path}")
    print(f"Nodes: { (nx + 1) * (ny + 1) * (nz + 1) }")
    print(f"Elements: {nx * ny * nz}")
