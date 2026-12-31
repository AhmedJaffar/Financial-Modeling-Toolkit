def circular_references(dependencies):
    """Return cycle paths in an explicitly supplied dependency graph."""
    visited, cycles = set(), []
    for root in dependencies:
        if root in visited:
            continue
        # Explicit stack: long dependency chains would exceed Python's recursion limit.
        path, position = [root], {root: 0}
        children = [iter(dependencies.get(root, ()))]
        while path:
            for child in children[-1]:
                if child in position:
                    cycles.append(tuple(path[position[child]:] + [child]))
                elif child not in visited:
                    position[child] = len(path)
                    path.append(child)
                    children.append(iter(dependencies.get(child, ())))
                    break
            else:
                node = path.pop()
                children.pop()
                del position[node]
                visited.add(node)
    return cycles
