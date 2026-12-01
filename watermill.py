import math

import cadquery as cq

class Watermill:
    CUT_MARGIN = 0.001

    ROD_DIAMETER = 4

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

    WHEEL_CAM_GAP = 4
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

    CAM_GAP = 1
    CAM_RADIUS = 28
    CAM_LOBE_COUNT = 2
    CAM_THICKNESS = 5
    CAM_LOBE_WIDTH = 5
    CAM_HUB_DIAMETER = 12

    HAMMER_GAP = 0.5
    HAMMER_REST = 10
    HAMMER_COUNT = 2
    HAMMER_REACH = 5
    HAMMER_WIDTH = 6
    HAMMER_LENGTH = 70
    HAMMER_HEIGHT = 6
    HAMMER_MIN_LIFT = 5

    HEAD_DROP = 15
    HEAD_LENGTH = 12
    HEAD_POSITION = 35

    PIVOT_TAIL = 6
    PIVOT_DEPTH = 10
    PIVOT_WIDTH = 5
    PIVOT_HEADROOM = 5

    ANVIL_MARGIN = 2

    BLOCK_WALL = 4
    BLOCK_WIDTH = 16
    BLOCK_HEADROOM = 7
    BLOCK_SOCKET_DEPTH = 6

    HOUSE_MARGIN = 4

    PIN_INSET = 8
    PIN_LENGTH = 3
    PIN_DIAMETER = 3
    PIN_HEADROOM = 0.5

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

        self.hammer_tip_x = -self.HAMMER_REACH
        self.pivot_x = self.hammer_tip_x - self.HAMMER_LENGTH
        self.head_x = self.hammer_tip_x - self.HEAD_POSITION

        self.hammer_z = self.axle_z + self.HAMMER_REST
        self.pivot_z = self.hammer_z + self.HAMMER_HEIGHT/2
        self.head_z = self.hammer_z - self.HEAD_DROP

        assert self.head_z > self.axle_z - self.wheel_radius, 'Hammer heads hang too low'

        assert self.CAM_HUB_DIAMETER/2 < self.HAMMER_REST, 'Cam hubs touch the hammers'

        release_z = math.sqrt(self.CAM_RADIUS**2 - self.HAMMER_REACH**2)

        self.tip_lift = release_z - self.HAMMER_REST
        self.head_lift = self.tip_lift*(self.HAMMER_LENGTH - self.HEAD_POSITION)/self.HAMMER_LENGTH

        assert self.head_lift >= self.HAMMER_MIN_LIFT, 'Cams do not lift the hammers enough'

        assert -self.head_x - self.HEAD_LENGTH/2 - self.CAM_RADIUS >= self.CAM_GAP, 'Cams reach the hammer heads'

        self.house_front_y = self.pivot_front_y - self.HOUSE_MARGIN
        self.house_rear_y = max(self.pivot_rear_y, self.block_rear_y) + self.HOUSE_MARGIN
        self.house_left_x = self.pivot_x - self.PIVOT_DEPTH/2 - self.HOUSE_MARGIN
        self.house_right_x = self.BLOCK_WIDTH/2 + self.HOUSE_MARGIN

        self.pier_right = -self.wheel_radius - self.PIER_GAP

        assert self.house_left_x > self.FRAME_LEFT + self.SILL_WIDTH, 'Hammers do not fit in the frame'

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

    def hammer(self, y):
        y0, y1 = y - self.HAMMER_WIDTH/2, y + self.HAMMER_WIDTH/2

        return (
            self.box(self.pivot_x - self.PIVOT_TAIL, self.hammer_tip_x, y0, y1, self.hammer_z, self.hammer_z + self.HAMMER_HEIGHT)
            .union(self.box(self.head_x - self.HEAD_LENGTH/2, self.head_x + self.HEAD_LENGTH/2, y0, y1, self.head_z, self.hammer_z + self.CUT_MARGIN))
            .cut(self.y_cylinder(self.bearing_radius, y0 - self.CUT_MARGIN, y1 + self.CUT_MARGIN, self.pivot_x, self.pivot_z))
        )

    def hammers(self):
        return [self.hammer(y) for y in self.hammer_ys]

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

        return sills.union(self.box(self.house_left_x, self.house_right_x, self.house_front_y, self.house_rear_y, 0, self.SILL_HEIGHT))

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

    def anvils(self):
        half_length = self.HEAD_LENGTH/2 + self.ANVIL_MARGIN
        half_width = self.HAMMER_WIDTH/2 + self.ANVIL_MARGIN

        anvils = None

        for y in self.hammer_ys:
            anvil = self.box(self.head_x - half_length, self.head_x + half_length, y - half_width, y + half_width, 0, self.head_z)

            anvils = anvil if anvils is None else anvils.union(anvil)

        return anvils

    def base(self):
        return self.sills().union(self.post()).union(self.block()).union(self.pivots()).union(self.anvils()).union(self.pier())

    def axle(self):
        return self.y_cylinder(self.rod_radius, self.post_outer_y, self.post_outer_y + self.axle_length, 0, self.axle_z)

    def pivot_rod(self):
        return self.y_cylinder(self.rod_radius, self.pivot_front_y, self.pivot_front_y + self.pivot_rod_length, self.pivot_x, self.pivot_z)

WOOD = 'hsl(30, 40%, 50%)'
IRON = 'hsl(0, 0%, 35%)'
STEEL = 'hsl(210, 10%, 70%)'
DARK_WOOD = 'hsl(30, 40%, 30%)'

watermill = Watermill()

show_object(watermill.base(), DARK_WOOD)
show_object(watermill.flume(), WOOD)
show_object(watermill.waterwheel(), WOOD)
show_object(watermill.shroud(), WOOD)
show_object(watermill.cams(), DARK_WOOD)
show_object(watermill.hammers(), IRON)
show_object(watermill.axle(), STEEL)
show_object(watermill.pivot_rod(), STEEL)
