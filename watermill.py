import math

import cadquery as cq

class Watermill:
    CUT_MARGIN = 0.001

    ROD_DIAMETER = 4
    ROD_TOP_GAP = 1

    FIT_CLEARANCE = 0.1
    PIN_CLEARANCE = 0.15
    BEARING_CLEARANCE = 0.25

    HUB_GAP = 0.5
    HUB_DIAMETER = 10

    SILL_WIDTH = 8
    SILL_HEIGHT = 5

    FRAME_LEFT = -115
    FRAME_RIGHT = 72

    POST_WIDTH = 10
    POST_DEPTH = 6
    POST_HEADROOM = 7

    WHEEL_COG_GAP = 4
    WHEEL_DIAMETER = 120
    WHEEL_GROUND_GAP = 5

    BUCKET_LEAN = 25
    BUCKET_COUNT = 16
    BUCKET_WIDTH = 25
    BUCKET_DEPTH = 20
    BUCKET_THICKNESS = 1.6

    SOLE_THICKNESS = 3
    SOLE_PIN_COUNT = 8
    SOLE_PIN_DIAMETER = 2

    SHROUD_THICKNESS = 2.4

    SPOKE_COUNT = 6
    SPOKE_WIDTH = 5

    KEY_WIDTH = 8

    COG_MARGIN = 3
    COG_THICKNESS = 4
    COG_PEG_COUNT = 24
    COG_HUB_DIAMETER = 12

    PEG_LENGTH = 8
    PEG_DIAMETER = 3

    MESH_BACKLASH = 1

    STAVE_COUNT = 8
    STAVE_LENGTH = 10
    STAVE_DIAMETER = 3
    STAVE_ENGAGEMENT = 5

    LANTERN_GAP = 1
    LANTERN_MARGIN = 2
    LANTERN_DIAMETER = 24
    LANTERN_THICKNESS = 3

    BLOCK_GAP = 1
    BLOCK_WALL = 1
    BLOCK_WIDTH = 16
    BLOCK_HEADROOM = 8
    BLOCK_SOCKET_DEPTH = 15

    SPINDLE_KEY_WIDTH = 10

    COLLAR_DIAMETER = 15

    LEG_GAP = 3
    LEG_WIDTH = 8

    PIN_INSET = 8
    PIN_LENGTH = 3
    PIN_DIAMETER = 3
    PIN_HEADROOM = 0.5

    HOUSE_MARGIN = 4

    FLOOR_GAP = 2
    FLOOR_DEPTH = 24
    FLOOR_THICKNESS = 4

    STONE_GAP = 0.5
    STONE_DIAMETER = 40

    EYE_CLEARANCE = 0.7

    BED_STONE_HEIGHT = 5

    RUNNER_HEIGHT = 8
    RUNNER_SOCKET_DEPTH = 6

    PIER_GAP = 10
    PIER_THICKNESS = 8

    ARCH_WIDTH = 25
    ARCH_HEIGHT = 50

    FLUME_GAP = 4
    FLUME_WALL = 1.6
    FLUME_WIDTH = 16
    FLUME_DEPTH = 8
    FLUME_DELIVERY = 8
    FLUME_FLOOR_LOW = 2
    FLUME_FLOOR_HIGH = 6

    def __init__(self):
        self.rod_radius = self.ROD_DIAMETER/2
        self.fit_radius = self.rod_radius + self.FIT_CLEARANCE
        self.bearing_radius = self.rod_radius + self.BEARING_CLEARANCE

        self.hub_radius = self.HUB_DIAMETER/2
        self.pin_radius = self.PIN_DIAMETER/2
        self.pin_hole_radius = self.pin_radius + self.PIN_CLEARANCE

        self.wheel_radius = self.WHEEL_DIAMETER/2
        self.sole_radius = self.wheel_radius - self.BUCKET_DEPTH
        self.sole_inner_radius = self.sole_radius - self.SOLE_THICKNESS
        self.sole_pin_radius = self.sole_radius - self.SOLE_THICKNESS/2

        self.axle_z = self.SILL_HEIGHT + self.WHEEL_GROUND_GAP + self.wheel_radius

        self.block_y = self.PEG_LENGTH + self.BLOCK_GAP
        self.hub_end_y = self.block_y - self.HUB_GAP
        self.cog_back_y = -self.COG_THICKNESS
        self.shroud_outer_y = self.cog_back_y - self.WHEEL_COG_GAP
        self.shroud_inner_y = self.shroud_outer_y - self.SHROUD_THICKNESS
        self.disc_inner_y = self.shroud_inner_y - self.BUCKET_WIDTH
        self.disc_outer_y = self.disc_inner_y - self.SHROUD_THICKNESS
        self.wheel_y = (self.disc_inner_y + self.shroud_inner_y)/2
        self.post_inner_y = self.disc_outer_y - self.HUB_GAP
        self.post_outer_y = self.post_inner_y - self.POST_DEPTH

        self.peg_radius = self.PEG_DIAMETER/2
        self.stave_radius = self.STAVE_DIAMETER/2

        self.lantern_radius = self.LANTERN_DIAMETER/2
        self.cog_radius = self.lantern_radius*self.COG_PEG_COUNT/self.STAVE_COUNT
        self.cog_outer_radius = self.cog_radius + self.peg_radius + self.COG_MARGIN
        self.cog_inner_radius = self.cog_radius - self.peg_radius - self.COG_MARGIN

        pitch = 2*math.pi*self.lantern_radius/self.STAVE_COUNT

        assert pitch - self.PEG_DIAMETER - self.STAVE_DIAMETER >= self.MESH_BACKLASH, 'Pegs and staves are too thick for the pitch'

        self.lantern_y = self.STAVE_ENGAGEMENT + self.lantern_radius
        self.lantern_disc_radius = self.lantern_radius + self.stave_radius + self.LANTERN_MARGIN

        assert self.lantern_y - self.lantern_disc_radius >= self.LANTERN_GAP, 'Lantern touches the cog wheel'

        chord = math.sqrt(self.lantern_disc_radius**2 - (self.lantern_y - self.PEG_LENGTH)**2)
        lowest_peg_z = self.axle_z + math.sqrt(self.cog_radius**2 - (chord + self.peg_radius)**2)

        self.lantern_z = lowest_peg_z - self.peg_radius - self.LANTERN_GAP
        self.lantern_bottom_z = self.lantern_z - self.LANTERN_THICKNESS
        self.cap_z = self.lantern_z + self.STAVE_LENGTH
        self.lantern_top_z = self.cap_z + self.LANTERN_THICKNESS

        assert self.cap_z - self.axle_z - self.cog_radius - self.peg_radius >= self.LANTERN_GAP, 'Pegs reach the lantern cap'

        self.floor_z = self.lantern_top_z + self.FLOOR_GAP
        self.bed_z = self.floor_z + self.FLOOR_THICKNESS
        self.runner_z = self.bed_z + self.BED_STONE_HEIGHT + self.STONE_GAP
        self.spindle_top_z = self.runner_z + self.RUNNER_SOCKET_DEPTH

        self.stone_radius = self.STONE_DIAMETER/2

        assert self.lantern_y - self.stone_radius > self.shroud_outer_y, 'Millstones reach the waterwheel'

        self.block_top_z = self.axle_z + self.BLOCK_HEADROOM
        self.block_rear_y = self.lantern_y + self.COLLAR_DIAMETER/2
        self.axle_socket_depth = self.lantern_y - self.fit_radius - self.BLOCK_WALL - self.block_y

        assert self.axle_socket_depth >= self.POST_DEPTH/2, 'Axle socket is too shallow'

        assert self.block_top_z - self.BLOCK_SOCKET_DEPTH > self.SILL_HEIGHT, 'Spindle socket reaches the ground'

        assert self.lantern_bottom_z > self.block_top_z, 'Lantern sits below the block'

        self.spindle_key_radius = self.SPINDLE_KEY_WIDTH/2/math.cos(math.pi/6)

        assert self.COLLAR_DIAMETER/2 > self.spindle_key_radius + self.FIT_CLEARANCE, 'Collar does not hold the lantern'

        self.eye_radius = self.spindle_key_radius + self.EYE_CLEARANCE

        self.leg_x = self.lantern_disc_radius + self.LEG_GAP + self.LEG_WIDTH/2
        self.house_half_width = self.leg_x + self.LEG_WIDTH/2 + self.HOUSE_MARGIN
        self.house_rear_y = self.lantern_y + self.FLOOR_DEPTH/2

        self.pier_right = -self.wheel_radius - self.PIER_GAP

        self.flume_z = self.axle_z + self.wheel_radius + self.FLUME_GAP
        self.flume_top_z = self.flume_z + self.FLUME_FLOOR_HIGH + self.FLUME_DEPTH
        self.flume_outer_width = self.FLUME_WIDTH + self.FLUME_WALL*2
        self.flume_pins = (self.FRAME_LEFT + self.PIN_INSET, self.pier_right - self.PIN_INSET)

        self.axle_length = self.block_y + self.axle_socket_depth - self.post_outer_y
        self.spindle_rod_bottom_z = self.block_top_z - self.BLOCK_SOCKET_DEPTH
        self.spindle_rod_length = self.spindle_top_z - self.ROD_TOP_GAP - self.spindle_rod_bottom_z

    def box(self, x0, x1, y0, y1, z0, z1):
        return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2))

    def y_cylinder(self, radius, y0, y1, x=0, z=0):
        return cq.Workplane('XZ', origin=(x, y0, z)).circle(radius).extrude(y0 - y1)

    def y_ring(self, inner_radius, outer_radius, y0, y1):
        return cq.Workplane('XZ', origin=(0, y0, 0)).circle(outer_radius).circle(inner_radius).extrude(y0 - y1)

    def y_hexagon(self, width, y0, y1):
        return cq.Workplane('XZ', origin=(0, y0, 0)).polygon(6, width/math.cos(math.pi/6)).extrude(y0 - y1)

    def y_prism(self, points, y0, y1):
        return cq.Workplane('XZ', origin=(0, y0, 0)).polyline(points).close().extrude(y0 - y1)

    def z_cylinder(self, radius, z0, z1, x=0, y=0):
        return cq.Workplane('XY', origin=(x, y, z0)).circle(radius).extrude(z1 - z0)

    def z_hexagon(self, width, z0, z1, x=0, y=0):
        return cq.Workplane('XY', origin=(x, y, z0)).polygon(6, width/math.cos(math.pi/6)).extrude(z1 - z0)

    def spokes(self, inner_radius, outer_radius, y0, y1, count, width):
        spoke = self.box(inner_radius, outer_radius, y0, y1, -width/2, width/2)

        spokes = spoke

        for i in range(1, count):
            spokes = spokes.union(spoke.rotate((0, 0, 0), (0, 1, 0), i*360/count))

        return spokes

    def polar(self, radius, angle):
        return radius*math.cos(angle), radius*math.sin(angle)

    def bucket(self, angle):
        lean = math.radians(self.BUCKET_LEAN)

        x0, z0 = self.polar(self.sole_pin_radius, angle)
        x1, z1 = self.polar(self.wheel_radius, angle + lean)

        length = math.hypot(x1 - x0, z1 - z0)

        nx, nz = -(z1 - z0)/length*self.BUCKET_THICKNESS/2, (x1 - x0)/length*self.BUCKET_THICKNESS/2

        points = [(x0 + nx, z0 + nz), (x1 + nx, z1 + nz), (x1 - nx, z1 - nz), (x0 - nx, z0 - nz)]

        return self.y_prism(points, self.disc_outer_y, self.shroud_inner_y)

    def sole_pin_positions(self):
        for i in range(self.SOLE_PIN_COUNT):
            yield self.polar(self.sole_pin_radius, (i + 0.5)*2*math.pi/self.SOLE_PIN_COUNT)

    def waterwheel(self):
        wheel = (
            self.y_ring(self.sole_inner_radius, self.wheel_radius, self.disc_outer_y, self.disc_inner_y)
            .union(self.y_ring(self.sole_inner_radius, self.sole_radius, self.disc_inner_y, self.shroud_inner_y))
            .union(self.spokes(0, self.sole_inner_radius + self.CUT_MARGIN, self.disc_outer_y, self.disc_inner_y, self.SPOKE_COUNT, self.SPOKE_WIDTH))
            .union(self.y_cylinder(self.hub_radius, self.disc_outer_y, self.cog_back_y))
            .union(self.y_hexagon(self.KEY_WIDTH, self.cog_back_y, self.hub_end_y))
        )

        buckets = self.bucket(0)

        for i in range(1, self.BUCKET_COUNT):
            buckets = buckets.union(self.bucket(i*2*math.pi/self.BUCKET_COUNT))

        wheel = wheel.union(buckets.intersect(self.y_cylinder(self.wheel_radius, self.disc_outer_y, self.shroud_inner_y)))

        for x, z in self.sole_pin_positions():
            wheel = wheel.union(self.y_cylinder(self.SOLE_PIN_DIAMETER/2, self.shroud_inner_y - self.CUT_MARGIN, self.shroud_outer_y, x, z))

        return wheel.cut(self.y_cylinder(self.bearing_radius, self.disc_outer_y - self.CUT_MARGIN, self.hub_end_y + self.CUT_MARGIN)).translate((0, 0, self.axle_z))

    def shroud(self):
        shroud = self.y_ring(self.sole_inner_radius, self.wheel_radius, self.shroud_inner_y, self.shroud_outer_y)

        for x, z in self.sole_pin_positions():
            shroud = shroud.cut(self.y_cylinder(self.SOLE_PIN_DIAMETER/2 + self.PIN_CLEARANCE, self.shroud_inner_y - self.CUT_MARGIN, self.shroud_outer_y + self.CUT_MARGIN, x, z))

        return shroud.translate((0, 0, self.axle_z))

    def cog_wheel(self):
        cog = (
            self.y_ring(self.cog_inner_radius, self.cog_outer_radius, self.cog_back_y, 0)
            .union(self.spokes(0, self.cog_inner_radius + self.CUT_MARGIN, self.cog_back_y, 0, self.SPOKE_COUNT, self.SPOKE_WIDTH))
            .union(self.y_cylinder(self.COG_HUB_DIAMETER/2, self.cog_back_y, self.hub_end_y))
        )

        for i in range(self.COG_PEG_COUNT):
            x, z = self.polar(self.cog_radius, (i + 0.5)*2*math.pi/self.COG_PEG_COUNT)

            cog = cog.union(self.y_cylinder(self.peg_radius, -self.CUT_MARGIN, self.PEG_LENGTH, x, z))

        return cog.cut(self.y_hexagon(self.KEY_WIDTH + self.FIT_CLEARANCE*2, self.cog_back_y - self.CUT_MARGIN, self.hub_end_y + self.CUT_MARGIN)).translate((0, 0, self.axle_z))

    def stave_positions(self):
        for i in range(self.STAVE_COUNT):
            x, y = self.polar(self.lantern_radius, i*2*math.pi/self.STAVE_COUNT)

            yield x, self.lantern_y + y

    def spindle_key_hole(self, z0, z1):
        return self.z_hexagon(self.SPINDLE_KEY_WIDTH + self.FIT_CLEARANCE*2, z0 - self.CUT_MARGIN, z1 + self.CUT_MARGIN, 0, self.lantern_y)

    def lantern(self):
        lantern = self.z_cylinder(self.lantern_disc_radius, self.lantern_bottom_z, self.lantern_z, 0, self.lantern_y)

        for x, y in self.stave_positions():
            lantern = lantern.union(self.z_cylinder(self.stave_radius, self.lantern_z - self.CUT_MARGIN, self.lantern_top_z, x, y))

        return lantern.cut(self.spindle_key_hole(self.lantern_bottom_z, self.lantern_z))

    def lantern_cap(self):
        cap = self.z_cylinder(self.lantern_disc_radius, self.cap_z, self.lantern_top_z, 0, self.lantern_y)

        for x, y in self.stave_positions():
            cap = cap.cut(self.z_cylinder(self.stave_radius + self.FIT_CLEARANCE, self.cap_z - self.CUT_MARGIN, self.lantern_top_z + self.CUT_MARGIN, x, y))

        return cap.cut(self.spindle_key_hole(self.cap_z, self.lantern_top_z))

    def spindle(self):
        return (
            self.z_cylinder(self.COLLAR_DIAMETER/2, self.block_top_z, self.lantern_bottom_z, 0, self.lantern_y)
            .union(self.z_hexagon(self.SPINDLE_KEY_WIDTH, self.lantern_bottom_z, self.spindle_top_z, 0, self.lantern_y))
            .cut(self.z_cylinder(self.bearing_radius, self.block_top_z - self.CUT_MARGIN, self.spindle_top_z + self.CUT_MARGIN, 0, self.lantern_y))
        )

    def floor(self):
        half_width = self.leg_x + self.LEG_WIDTH/2

        floor = (
            self.box(-half_width, half_width, self.lantern_y - self.FLOOR_DEPTH/2, self.house_rear_y, self.floor_z, self.bed_z)
            .union(self.z_cylinder(self.stone_radius, self.bed_z - self.CUT_MARGIN, self.bed_z + self.BED_STONE_HEIGHT, 0, self.lantern_y))
            .cut(self.z_cylinder(self.eye_radius, self.floor_z - self.CUT_MARGIN, self.bed_z + self.BED_STONE_HEIGHT + self.CUT_MARGIN, 0, self.lantern_y))
        )

        for side in (-1, 1):
            floor = floor.cut(self.z_cylinder(self.pin_hole_radius, self.floor_z - self.CUT_MARGIN, self.floor_z + self.PIN_LENGTH + self.PIN_HEADROOM, side*self.leg_x, self.lantern_y))

        return floor

    def runner_stone(self):
        return (
            self.z_cylinder(self.stone_radius, self.runner_z, self.runner_z + self.RUNNER_HEIGHT, 0, self.lantern_y)
            .cut(self.spindle_key_hole(self.runner_z, self.spindle_top_z - self.CUT_MARGIN))
        )

    def flume(self):
        channel = [
            (self.FRAME_LEFT + self.FLUME_WALL, self.flume_z + self.FLUME_FLOOR_HIGH),
            (self.FLUME_DELIVERY + self.CUT_MARGIN, self.flume_z + self.FLUME_FLOOR_LOW),
            (self.FLUME_DELIVERY + self.CUT_MARGIN, self.flume_top_z + self.CUT_MARGIN),
            (self.FRAME_LEFT + self.FLUME_WALL, self.flume_top_z + self.CUT_MARGIN),
        ]

        flume = (
            self.box(self.FRAME_LEFT, self.FLUME_DELIVERY, self.wheel_y - self.flume_outer_width/2, self.wheel_y + self.flume_outer_width/2, self.flume_z, self.flume_top_z)
            .cut(self.y_prism(channel, self.wheel_y - self.FLUME_WIDTH/2, self.wheel_y + self.FLUME_WIDTH/2))
        )

        for x in self.flume_pins:
            flume = flume.cut(self.z_cylinder(self.pin_hole_radius, self.flume_z - self.CUT_MARGIN, self.flume_z + self.PIN_LENGTH + self.PIN_HEADROOM, x, self.wheel_y))

        return flume

    def pin(self, x, y, z):
        return self.z_cylinder(self.pin_radius, z - self.CUT_MARGIN, z + self.PIN_LENGTH, x, y)

    def pier(self):
        arch_x = (self.FRAME_LEFT + self.pier_right)/2
        arch_radius = self.ARCH_WIDTH/2
        arch_spring = self.ARCH_HEIGHT - arch_radius

        y0, y1 = self.wheel_y - self.PIER_THICKNESS/2, self.wheel_y + self.PIER_THICKNESS/2

        arch = (
            self.box(arch_x - arch_radius, arch_x + arch_radius, y0 - self.CUT_MARGIN, y1 + self.CUT_MARGIN, self.SILL_HEIGHT, arch_spring)
            .union(self.y_cylinder(arch_radius, y0 - self.CUT_MARGIN, y1 + self.CUT_MARGIN, arch_x, arch_spring))
        )

        pier = self.box(self.FRAME_LEFT, self.pier_right, y0, y1, 0, self.flume_z).cut(arch)

        for x in self.flume_pins:
            pier = pier.union(self.pin(x, self.wheel_y, self.flume_z))

        return pier

    def sills(self):
        front_y = self.post_outer_y - (self.SILL_WIDTH - self.POST_DEPTH)/2

        sills = (
            self.box(self.FRAME_LEFT, self.FRAME_RIGHT, front_y, front_y + self.SILL_WIDTH, 0, self.SILL_HEIGHT)
            .union(self.box(self.FRAME_LEFT, self.FRAME_RIGHT, self.house_rear_y - self.SILL_WIDTH, self.house_rear_y, 0, self.SILL_HEIGHT))
            .union(self.box(self.FRAME_LEFT, self.FRAME_LEFT + self.SILL_WIDTH, front_y, self.house_rear_y, 0, self.SILL_HEIGHT))
            .union(self.box(self.FRAME_RIGHT - self.SILL_WIDTH, self.FRAME_RIGHT, front_y, self.house_rear_y, 0, self.SILL_HEIGHT))
        )

        return sills.union(self.box(-self.house_half_width, self.house_half_width, self.shroud_outer_y, self.house_rear_y, 0, self.SILL_HEIGHT))

    def post(self):
        return (
            self.box(-self.POST_WIDTH/2, self.POST_WIDTH/2, self.post_outer_y, self.post_inner_y, 0, self.axle_z + self.POST_HEADROOM)
            .cut(self.y_cylinder(self.fit_radius, self.post_outer_y - self.CUT_MARGIN, self.post_inner_y + self.CUT_MARGIN, 0, self.axle_z))
        )

    def block(self):
        return (
            self.box(-self.BLOCK_WIDTH/2, self.BLOCK_WIDTH/2, self.block_y, self.block_rear_y, 0, self.block_top_z)
            .cut(self.y_cylinder(self.fit_radius, self.block_y - self.CUT_MARGIN, self.block_y + self.axle_socket_depth, 0, self.axle_z))
            .cut(self.z_cylinder(self.fit_radius, self.spindle_rod_bottom_z, self.block_top_z + self.CUT_MARGIN, 0, self.lantern_y))
        )

    def legs(self):
        legs = None

        for side in (-1, 1):
            x = side*self.leg_x

            leg = (
                self.box(x - self.LEG_WIDTH/2, x + self.LEG_WIDTH/2, self.lantern_y - self.LEG_WIDTH/2, self.lantern_y + self.LEG_WIDTH/2, 0, self.floor_z)
                .union(self.pin(x, self.lantern_y, self.floor_z))
            )

            legs = leg if legs is None else legs.union(leg)

        return legs

    def base(self):
        return self.sills().union(self.post()).union(self.block()).union(self.legs()).union(self.pier())

    def axle(self):
        return self.y_cylinder(self.rod_radius, self.post_outer_y, self.post_outer_y + self.axle_length, 0, self.axle_z)

    def spindle_rod(self):
        return self.z_cylinder(self.rod_radius, self.spindle_rod_bottom_z, self.spindle_rod_bottom_z + self.spindle_rod_length, 0, self.lantern_y)

WOOD = 'hsl(30, 40%, 50%)'
STEEL = 'hsl(210, 10%, 70%)'
STONE = 'hsl(40, 10%, 65%)'
DARK_WOOD = 'hsl(30, 40%, 30%)'

watermill = Watermill()

show_object(watermill.base(), DARK_WOOD)
show_object(watermill.flume(), WOOD)
show_object(watermill.waterwheel(), WOOD)
show_object(watermill.shroud(), WOOD)
show_object(watermill.cog_wheel(), WOOD)
show_object(watermill.lantern(), WOOD)
show_object(watermill.lantern_cap(), WOOD)
show_object(watermill.spindle(), DARK_WOOD)
show_object(watermill.floor(), DARK_WOOD)
show_object(watermill.runner_stone(), STONE)
show_object(watermill.axle(), STEEL)
show_object(watermill.spindle_rod(), STEEL)
