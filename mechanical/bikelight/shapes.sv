// The few plain figures the parts are made of, each drawn in its own frame's datums and given
// its sides in that frame: so `y0: 0mm, y1: 3mm` is where it stands, whichever view it is drawn in.
// The front's normal is -y, so an ordinate along it is -y.
unit mm
use std
use std.solids

// A polygon through the places listed, `(u, v)` in the plane.
component Poly(on: plane, at: group) {
  in on {
    cycle p in at {
      k := point
      fix((p.x, p.y)) k
      side := line(k, next.k)
    }
    sec := face(side)
  }
}

// A rectangle's loop in a plane, square or rounded.
component Rect(on: plane, u0: Length, u1: Length, v0: Length, v1: Length) {
  in on {
    a := point
    b := point
    c := point
    d := point
    fix((u0, v0)) a
    fix((u1, v0)) b
    fix((u1, v1)) c
    fix((u0, v1)) d
    loop := (s := line(a, b)) -> (e := line(b, c)) -> (n := line(c, d)) -> (w := line(d, a)) -> close
  }
}
component RRect(on: plane, u0: Length, u1: Length, v0: Length, v1: Length, r: Length) {
  in on {
    a := point
    b := point
    c := point
    d := point
    fix((u0, v0)) a
    fix((u1, v0)) b
    fix((u1, v1)) c
    fix((u0, v1)) d
    loop := (s := line(a, b)) -> round(r: r) (e := line(b, c)) -> round(r: r)
            (n := line(c, d)) -> round(r: r) (w := line(d, a)) -> round(r: r) close
  }
}

// A disc, about a place in a plane.
component Disc(on: plane, cu: Length, cv: Length, d: Length) {
  in on {
    o := point
    fix((cu, cv)) o
    rim := radius(d / 2) circle(center: o)
    sec := face(rim)
  }
}

// A box, by its six sides; square, or rounded along one direction.
component Box(x0: Length, x1: Length, y0: Length, y1: Length, z0: Length, z1: Length) {
  f := Rect(std.front, u0: x0, u1: x1, v0: z0, v1: z1)
  body := solid(std.solids.Prism(f.loop, from: -y1, to: -y0))
}
component RBoxX(x0: Length, x1: Length, y0: Length, y1: Length, z0: Length, z1: Length, r: Length) {
  f := RRect(std.side, u0: y0, u1: y1, v0: z0, v1: z1, r: r)
  body := solid(std.solids.Prism(f.loop, from: x0, to: x1))
}
component RBoxY(x0: Length, x1: Length, y0: Length, y1: Length, z0: Length, z1: Length, r: Length) {
  f := RRect(std.front, u0: x0, u1: x1, v0: z0, v1: z1, r: r)
  body := solid(std.solids.Prism(f.loop, from: -y1, to: -y0))
}

// A cylinder, between two stations; and a drill, which goes through everything it is cut from.
component CylX(y: Length, z: Length, d: Length, x0: Length, x1: Length) {
  f := Disc(std.side, cu: y, cv: z, d: d)
  body := solid(std.solids.Prism(f.sec, from: x0, to: x1))
}
component CylY(x: Length, z: Length, d: Length, y0: Length, y1: Length) {
  f := Disc(std.front, cu: x, cv: z, d: d)
  body := solid(std.solids.Prism(f.sec, from: -y1, to: -y0))
}
component CylZ(x: Length, y: Length, d: Length, z0: Length, z1: Length) {
  f := Disc(std.top, cu: x, cv: y, d: d)
  body := solid(std.solids.Prism(f.sec, from: z0, to: z1))
}
component Drill(on: plane, cu: Length, cv: Length, d: Length) {
  f := Disc(on, cu: cu, cv: cv, d: d)
  body := solid(std.solids.Through(f.sec))
}

// A nut's hexagon, by its flats, a corner along the plane's u.  (A face through an instance of
// std.shapes.Hex is refused, so the ring is drawn here.)
component Hex(on: plane, cu: Length, cv: Length, af: Length, from: Length, to: Length) {
  in on {
    o := point
    fix((cu, cv)) o
    ring 6 about o {
      k := point hint((cu + af / sqrt(3), cv))
      side := line(k, next.k)
    }
    o distance(af / sqrt(3), along: u) k[0]
    o level(v) k[0]
  }
  body := solid(std.solids.Prism(face(side), from: from, to: to))
}
