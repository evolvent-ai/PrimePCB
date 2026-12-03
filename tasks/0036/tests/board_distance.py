"""Shortest planar comparison distance inside the published slotted board."""
import heapq
import math
from shapely.geometry import LineString, Point, shape


class BoardDistance:
    def __init__(self, data):
        # This is a centerline comparison, independent of submitted routing.
        # Existing copper cannot increase the permitted routing budget.
        self.domain = shape(data['board_boundary'])
        if self.domain.geom_type != 'Polygon' or not self.domain.is_valid:
            raise ValueError('A valid connected PCB polygon is required')
        rings = [self.domain.exterior, *self.domain.interiors]
        self.vertices = list(dict.fromkeys(tuple(p) for r in rings for p in list(r.coords)[:-1]))
        if len(self.vertices) > 256:
            raise ValueError('Board comparison geometry exceeds vertex budget')
        self.visible_domain = self.domain.buffer(1e-8)
        self.edges = [[] for _ in self.vertices]
        for i, a in enumerate(self.vertices):
            for j in range(i):
                b = self.vertices[j]
                if self.visible(a, b):
                    distance = math.dist(a, b)
                    self.edges[i].append((j, distance))
                    self.edges[j].append((i, distance))

    def visible(self, a, b):
        return self.visible_domain.covers(LineString([a, b]))

    def distance(self, a, b):
        a, b = tuple(a), tuple(b)
        if not all(self.visible_domain.covers(Point(p)) for p in (a, b)):
            raise ValueError('Comparison endpoint lies outside PCB')
        if a == b:
            return 0.
        if self.visible(a, b):
            return math.dist(a, b)
        n = len(self.vertices)
        edges = [list(row) for row in self.edges] + [[], []]
        for index, endpoint in ((n, a), (n + 1, b)):
            for i, point in enumerate(self.vertices):
                if self.visible(endpoint, point):
                    distance = math.dist(endpoint, point)
                    edges[index].append((i, distance))
                    edges[i].append((index, distance))
        distances, queue = {n: 0.}, [(0., n)]
        while queue:
            distance, node = heapq.heappop(queue)
            if distance != distances[node]:
                continue
            if node == n + 1:
                return distance
            for neighbor, length in edges[node]:
                candidate = distance + length
                if candidate < distances.get(neighbor, math.inf):
                    distances[neighbor] = candidate
                    heapq.heappush(queue, (candidate, neighbor))
        raise ValueError('No planar connection inside published PCB outline')
