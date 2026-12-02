import math

import cadquery as cq

class Watermill:

    KEY_WIDTH = 8

    SOW_HEIGHT = 12

    CUT_MARGIN = 0.001

    SILL_WIDTH = 8
    SILL_HEIGHT = 5

    SPOKE_COUNT = 6
    SPOKE_WIDTH = 5

    TAIL_REACH = 16
    TAIL_LENGTH = 25
    TAIL_STROKE = 8

    ARCH_WIDTH = 25
    ARCH_HEIGHT = 50

    FRAME_LEFT = -115
    FRAME_RIGHT = 100

    ROD_DIAMETER = 4

    STUMP_MARGIN = 3

    HOUSE_MARGIN = 4

    HUB_GAP = 0.5
    HUB_DIAMETER = 10

    PIN_INSET = 8
    PIN_LENGTH = 3
    PIN_DIAMETER = 3
    PIN_HEADROOM = 0.5

    POST_WIDTH = 10
    POST_DEPTH = 6
    POST_HEADROOM = 7

    TANG_SIZE = 5
    TANG_DEPTH = 4
    TANG_HEADROOM = 0.5

    PIVOT_WIDTH = 5
    PIVOT_DEPTH = 10
    PIVOT_HEADROOM = 5

    PIER_GAP = 10
    PIER_THICKNESS = 8

    HAMMER_GAP = 0.5
    HAMMER_COUNT = 2
    HAMMER_WIDTH = 6
    HAMMER_HEIGHT = 6
    HAMMER_MIN_LIFT = 10

    HANDLE_LENGTH = 40
    HANDLE_OVERHANG = 3

    WHEEL_CAM_GAP = 8
    WHEEL_DIAMETER = 120
    WHEEL_GROUND_GAP = 5

    HEAD_TOP = 3
    HEAD_TAPER = 6
    HEAD_WIDTH = 10
    HEAD_HEIGHT = 23
    HEAD_LENGTH = 10
    HEAD_FACE_LENGTH = 6

    FLUME_GAP = 4
    FLUME_WALL = 1.6
    FLUME_WIDTH = 16
    FLUME_DEPTH = 8
    FLUME_DELIVERY = 8
    FLUME_FLOOR_LOW = 2
    FLUME_FLOOR_HIGH = 6

    CAM_GAP = 1
    CAM_RADIUS = 20
    CAM_LOBE_COUNT = 2
    CAM_THICKNESS = 5
    CAM_LOBE_WIDTH = 5
    CAM_HUB_DIAMETER = 12

    BUCKET_LEAN = 25
    BUCKET_COUNT = 16
    BUCKET_WIDTH = 25
    BUCKET_DEPTH = 20
    BUCKET_THICKNESS = 1.6

    SHROUD_THICKNESS = 2.4

    SOLE_THICKNESS = 3
    SOLE_PIN_COUNT = 8
    SOLE_PIN_DIAMETER = 2

    BLOCK_WALL = 4
    BLOCK_WIDTH = 16
    BLOCK_HEADROOM = 7
    BLOCK_SOCKET_DEPTH = 6

    FIT_CLEARANCE = 0.1
    PIN_CLEARANCE = 0.15
    BEARING_CLEARANCE = 0.25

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

        self.shroud_outer_y = -self.WHEEL_CAM_GAP
        self.shroud_inner_y = self.shroud_outer_y - self.SHROUD_THICKNESS
        self.disc_inner_y = self.shroud_inner_y - self.BUCKET_WIDTH
        self.disc_outer_y = self.disc_inner_y - self.SHROUD_THICKNESS
        self.wheel_y = (self.disc_inner_y + self.shroud_inner_y)/2
        self.post_inner_y = self.disc_outer_y - self.HUB_GAP
        self.post_outer_y = self.post_inner_y - self.POST_DEPTH

        self.hammer_pitch = self.HAMMER_WIDTH + self.HAMMER_GAP*2 + self.PIVOT_WIDTH
        self.hammer_ys = [self.CAM_THICKNESS/2 + i*self.hammer_pitch for i in range(self.HAMMER_COUNT)]

        assert self.CAM_THICKNESS <= self.HAMMER_WIDTH, 'Cams are wider than the hammers'

        self.cam_end_y = self.hammer_ys[-1] + self.CAM_THICKNESS/2
        self.block_y = self.cam_end_y + self.HUB_GAP
        self.block_rear_y = self.block_y + self.BLOCK_SOCKET_DEPTH + self.BLOCK_WALL
        self.block_top_z = self.axle_z + self.BLOCK_HEADROOM

        self.pivot_front_y = self.hammer_ys[0] - self.HAMMER_WIDTH/2 - self.HAMMER_GAP - self.PIVOT_WIDTH
        self.pivot_rear_y = self.hammer_ys[-1] + self.HAMMER_WIDTH/2 + self.HAMMER_GAP + self.PIVOT_WIDTH

        cam_reach = math.sqrt(self.CAM_RADIUS**2 - self.TAIL_REACH**2)

        assert self.TAIL_STROKE < cam_reach*2, 'Cams miss the hammer tails'

        assert self.TAIL_REACH - self.CAM_HUB_DIAMETER/2 >= self.CAM_GAP, 'Hammer tails touch the cam hubs'

        self.hammer_top_z = self.axle_z - cam_reach + self.TAIL_STROKE
        self.hammer_z = self.hammer_top_z - self.HAMMER_HEIGHT
        self.pivot_z = self.hammer_top_z - self.HAMMER_HEIGHT/2

        self.pivot_x = self.TAIL_REACH + self.TAIL_LENGTH
        self.head_x = self.pivot_x + self.HANDLE_LENGTH
        self.handle_end_x = self.head_x + self.HEAD_LENGTH/2 + self.HANDLE_OVERHANG

        self.head_top_z = self.hammer_top_z + self.HEAD_TOP
        self.head_z = self.head_top_z - self.HEAD_HEIGHT

        assert self.head_z + self.HEAD_TAPER < self.hammer_z, 'Hammer heads are too short for the handles'

        assert self.HEAD_WIDTH < self.hammer_pitch, 'Hammer heads touch each other'

        assert self.pivot_front_y - self.shroud_outer_y >= self.CAM_GAP or self.pivot_x - self.PIVOT_DEPTH/2 > self.wheel_radius, 'Pivots reach the waterwheel'

        self.head_lift = self.TAIL_STROKE*self.HANDLE_LENGTH/self.TAIL_LENGTH

        assert self.head_lift >= self.HAMMER_MIN_LIFT, 'Cams do not lift the hammers enough'

        self.sow_z = self.head_z - self.SOW_HEIGHT

        assert self.sow_z - self.TANG_DEPTH - self.TANG_HEADROOM > self.SILL_HEIGHT, 'Sow block is too tall'

        self.stump_half_length = self.HEAD_LENGTH/2 + self.STUMP_MARGIN
        self.stump_y0 = self.hammer_ys[0] - self.HEAD_WIDTH/2 - self.STUMP_MARGIN
        self.stump_y1 = self.hammer_ys[-1] + self.HEAD_WIDTH/2 + self.STUMP_MARGIN
        self.stump_y = (self.stump_y0 + self.stump_y1)/2

        assert self.head_x + self.stump_half_length <= self.FRAME_RIGHT, 'Stump does not fit in the frame'

        self.house_front_y = self.pivot_front_y - self.HOUSE_MARGIN
        self.house_rear_y = max(self.pivot_rear_y, self.block_rear_y, self.stump_y1) + self.HOUSE_MARGIN
        self.house_left_x = -self.BLOCK_WIDTH/2 - self.HOUSE_MARGIN

        self.pier_right = -self.wheel_radius - self.PIER_GAP

        self.flume_z = self.axle_z + self.wheel_radius + self.FLUME_GAP
        self.flume_top_z = self.flume_z + self.FLUME_FLOOR_HIGH + self.FLUME_DEPTH
        self.flume_outer_width = self.FLUME_WIDTH + self.FLUME_WALL*2
        self.flume_pins = (self.FRAME_LEFT + self.PIN_INSET, self.pier_right - self.PIN_INSET)

        self.axle_length = self.block_y + self.BLOCK_SOCKET_DEPTH - self.post_outer_y
        self.pivot_rod_length = self.pivot_rear_y - self.pivot_front_y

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
            .union(self.y_cylinder(self.hub_radius, self.disc_outer_y, 0))
            .union(self.y_hexagon(self.KEY_WIDTH, 0, self.cam_end_y))
        )

        buckets = self.bucket(0)

        for i in range(1, self.BUCKET_COUNT):
            buckets = buckets.union(self.bucket(i*2*math.pi/self.BUCKET_COUNT))

        wheel = wheel.union(buckets.intersect(self.y_cylinder(self.wheel_radius, self.disc_outer_y, self.shroud_inner_y)))

        for x, z in self.sole_pin_positions():
            wheel = wheel.union(self.y_cylinder(self.SOLE_PIN_DIAMETER/2, self.shroud_inner_y - self.CUT_MARGIN, self.shroud_outer_y, x, z))

        return wheel.cut(self.y_cylinder(self.bearing_radius, self.disc_outer_y - self.CUT_MARGIN, self.cam_end_y + self.CUT_MARGIN)).translate((0, 0, self.axle_z))

    def shroud(self):
        shroud = self.y_ring(self.sole_inner_radius, self.wheel_radius, self.shroud_inner_y, self.shroud_outer_y)

        for x, z in self.sole_pin_positions():
            shroud = shroud.cut(self.y_cylinder(self.SOLE_PIN_DIAMETER/2 + self.PIN_CLEARANCE, self.shroud_inner_y - self.CUT_MARGIN, self.shroud_outer_y + self.CUT_MARGIN, x, z))

        return shroud.translate((0, 0, self.axle_z))

    def cam(self, index):
        y0 = self.hammer_ys[index] - self.CAM_THICKNESS/2
        y1 = y0 + self.CAM_THICKNESS

        end_y = self.hammer_ys[index + 1] - self.CAM_THICKNESS/2 if index + 1 < self.HAMMER_COUNT else y1

        tip = self.CAM_RADIUS - self.CAM_LOBE_WIDTH/2

        lobe = (
            self.box(0, tip, y0, y1, -self.CAM_LOBE_WIDTH/2, self.CAM_LOBE_WIDTH/2)
            .union(self.y_cylinder(self.CAM_LOBE_WIDTH/2, y0, y1, tip, 0))
        )

        cam = self.y_cylinder(self.CAM_HUB_DIAMETER/2, y0, end_y)

        for i in range(self.CAM_LOBE_COUNT):
            angle = (i/self.CAM_LOBE_COUNT + index/(self.CAM_LOBE_COUNT*self.HAMMER_COUNT))*360

            cam = cam.union(lobe.rotate((0, 0, 0), (0, 1, 0), angle))

        return cam.cut(self.y_hexagon(self.KEY_WIDTH + self.FIT_CLEARANCE*2, y0 - self.CUT_MARGIN, end_y + self.CUT_MARGIN)).translate((0, 0, self.axle_z))

    def cams(self):
        return [self.cam(i) for i in range(self.HAMMER_COUNT)]

    def handle(self, y):
        y0, y1 = y - self.HAMMER_WIDTH/2, y + self.HAMMER_WIDTH/2

        return (
            self.box(self.TAIL_REACH, self.handle_end_x, y0, y1, self.hammer_z, self.hammer_top_z)
            .cut(self.y_cylinder(self.bearing_radius, y0 - self.CUT_MARGIN, y1 + self.CUT_MARGIN, self.pivot_x, self.pivot_z))
        )

    def head(self, y):
        x0, x1 = self.head_x - self.HEAD_LENGTH/2, self.head_x + self.HEAD_LENGTH/2

        face = self.HEAD_FACE_LENGTH/2

        shoulder_z = self.head_z + self.HEAD_TAPER

        profile = [
            (x0, self.head_top_z),
            (x1, self.head_top_z),
            (x1, shoulder_z),
            (self.head_x + face, self.head_z),
            (self.head_x - face, self.head_z),
            (x0, shoulder_z),
        ]

        eye = self.HAMMER_WIDTH/2 + self.FIT_CLEARANCE

        return (
            self.y_prism(profile, y - self.HEAD_WIDTH/2, y + self.HEAD_WIDTH/2)
            .cut(self.box(x0 - self.CUT_MARGIN, x1 + self.CUT_MARGIN, y - eye, y + eye, self.hammer_z - self.FIT_CLEARANCE, self.hammer_top_z + self.FIT_CLEARANCE))
        )

    def handles(self):
        return [self.handle(y) for y in self.hammer_ys]

    def heads(self):
        return [self.head(y) for y in self.hammer_ys]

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

        return sills.union(self.box(self.house_left_x, self.FRAME_RIGHT, self.house_front_y, self.house_rear_y, 0, self.SILL_HEIGHT))

    def post(self):
        return (
            self.box(-self.POST_WIDTH/2, self.POST_WIDTH/2, self.post_outer_y, self.post_inner_y, 0, self.axle_z + self.POST_HEADROOM)
            .cut(self.y_cylinder(self.fit_radius, self.post_outer_y - self.CUT_MARGIN, self.post_inner_y + self.CUT_MARGIN, 0, self.axle_z))
        )

    def block(self):
        return (
            self.box(-self.BLOCK_WIDTH/2, self.BLOCK_WIDTH/2, self.block_y, self.block_rear_y, 0, self.block_top_z)
            .cut(self.y_cylinder(self.fit_radius, self.block_y - self.CUT_MARGIN, self.block_y + self.BLOCK_SOCKET_DEPTH, 0, self.axle_z))
        )

    def pivots(self):
        x0, x1 = self.pivot_x - self.PIVOT_DEPTH/2, self.pivot_x + self.PIVOT_DEPTH/2

        top = self.pivot_z + self.PIVOT_HEADROOM

        pivots = None

        for i in range(self.HAMMER_COUNT + 1):
            y0 = self.pivot_front_y + i*self.hammer_pitch

            pivot = (
                self.box(x0, x1, y0, y0 + self.PIVOT_WIDTH, 0, top)
                .cut(self.y_cylinder(self.fit_radius, y0 - self.CUT_MARGIN, y0 + self.PIVOT_WIDTH + self.CUT_MARGIN, self.pivot_x, self.pivot_z))
            )

            pivots = pivot if pivots is None else pivots.union(pivot)

        return pivots

    def tang(self, x, y, z):
        half = self.TANG_SIZE/2

        return self.box(x - half, x + half, y - half, y + half, z - self.TANG_DEPTH, z + self.CUT_MARGIN)

    def socket(self, x, y, z):
        half = self.TANG_SIZE/2 + self.FIT_CLEARANCE

        return self.box(x - half, x + half, y - half, y + half, z - self.TANG_DEPTH - self.TANG_HEADROOM, z + self.CUT_MARGIN)

    def stump_footprint(self, z0, z1):
        return self.box(self.head_x - self.stump_half_length, self.head_x + self.stump_half_length, self.stump_y0, self.stump_y1, z0, z1)

    def stump(self):
        return self.stump_footprint(0, self.sow_z).cut(self.socket(self.head_x, self.stump_y, self.sow_z))

    def sow_block(self):
        return self.stump_footprint(self.sow_z, self.head_z).union(self.tang(self.head_x, self.stump_y, self.sow_z))

    def base(self):
        return self.sills().union(self.post()).union(self.block()).union(self.pivots()).union(self.stump()).union(self.pier())

    def axle(self):
        return self.y_cylinder(self.rod_radius, self.post_outer_y, self.post_outer_y + self.axle_length, 0, self.axle_z)

    def pivot_rod(self):
        return self.y_cylinder(self.rod_radius, self.pivot_front_y, self.pivot_front_y + self.pivot_rod_length, self.pivot_x, self.pivot_z)

WOOD = 'hsl(30, 40%, 50%)'
IRON = 'hsl(0, 0%, 40%)'
STEEL = 'hsl(210, 10%, 70%)'
DARK_WOOD = 'hsl(30, 40%, 30%)'

WHEEL_OPACITY = 0.5

watermill = Watermill()

show_object(watermill.base(), DARK_WOOD)
show_object(watermill.flume(), WOOD)
show_object(watermill.waterwheel(), WOOD, WHEEL_OPACITY)
show_object(watermill.shroud(), WOOD, WHEEL_OPACITY)
show_object(watermill.cams(), DARK_WOOD)
show_object(watermill.handles(), WOOD)
show_object(watermill.heads(), IRON)
show_object(watermill.sow_block(), IRON)
show_object(watermill.axle(), STEEL)
show_object(watermill.pivot_rod(), STEEL)
