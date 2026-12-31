struct Body {
    x: f64,
    y: f64,
    z: f64,
    vx: f64,
    vy: f64,
    vz: f64,
    mass: f64,
}

const SOLAR: f64 = 4.0 * 3.141592653589793 * 3.141592653589793;
const YEAR: f64 = 365.24;

fn planet(x: f64, y: f64, z: f64, vx: f64, vy: f64, vz: f64, mass: f64) -> Body {
    Body { x, y, z, vx: vx * YEAR, vy: vy * YEAR, vz: vz * YEAR, mass: mass * SOLAR }
}

fn advance(bodies: &mut [Body], dt: f64) {
    for i in 0..bodies.len() {
        let (head, tail) = bodies.split_at_mut(i + 1);
        let one = &mut head[i];
        for other in tail {
            let dx = one.x - other.x;
            let dy = one.y - other.y;
            let dz = one.z - other.z;
            let squared = dx * dx + dy * dy + dz * dz;
            let mag = dt / (squared * squared.sqrt());
            let near = one.mass * mag;
            let far = other.mass * mag;
            one.vx -= dx * far;
            one.vy -= dy * far;
            one.vz -= dz * far;
            other.vx += dx * near;
            other.vy += dy * near;
            other.vz += dz * near;
        }
    }
    for body in bodies {
        body.x += dt * body.vx;
        body.y += dt * body.vy;
        body.z += dt * body.vz;
    }
}

fn energy(bodies: &[Body]) -> f64 {
    let mut sum = 0.0;
    for (i, body) in bodies.iter().enumerate() {
        sum += 0.5 * body.mass * (body.vx * body.vx + body.vy * body.vy + body.vz * body.vz);
        for other in &bodies[i + 1..] {
            let dx = body.x - other.x;
            let dy = body.y - other.y;
            let dz = body.z - other.z;
            sum -= body.mass * other.mass / (dx * dx + dy * dy + dz * dz).sqrt();
        }
    }
    sum
}

fn main() {
    let mut bodies = vec![
        Body { x: 0.0, y: 0.0, z: 0.0, vx: 0.0, vy: 0.0, vz: 0.0, mass: SOLAR },
        planet(4.84143144246472090230e+00, -1.16032004402742838667e+00, -1.03622044471123090770e-01, 1.66007664274403694446e-03, 7.69901118419740425324e-03, -6.90460016972063023101e-05, 9.54791938424326608907e-04),
        planet(8.34336671824457987394e+00, 4.12479856412430479406e+00, -4.03523417114321381049e-01, -2.76742510726862411077e-03, 4.99852801234917238300e-03, 2.30417297573763929095e-05, 2.85885980666130812415e-04),
        planet(1.28943695621391309931e+01, -1.51111514016986312469e+01, -2.23307578892655733682e-01, 2.96460137564761617735e-03, 2.37847173959480950905e-03, -2.96589568540237561983e-05, 4.36624404335156298001e-05),
        planet(1.53796971148509165061e+01, -2.59193146099879640042e+01, 1.79258772950371181309e-01, 2.68067772490389322440e-03, 1.62824170038242295273e-03, -9.51592254519715870471e-05, 5.15138902046611451319e-05),
    ];
    let (mut px, mut py, mut pz) = (0.0, 0.0, 0.0);
    for body in &bodies {
        px += body.vx * body.mass;
        py += body.vy * body.mass;
        pz += body.vz * body.mass;
    }
    bodies[0].vx = -px / SOLAR;
    bodies[0].vy = -py / SOLAR;
    bodies[0].vz = -pz / SOLAR;
    let before = energy(&bodies);
    for _ in 0..5_000_000 {
        advance(&mut bodies, 0.01);
    }
    println!("{}", (before * 1_000_000_000.0) as i64);
    println!("{}", (energy(&bodies) * 1_000_000_000.0) as i64);
}
