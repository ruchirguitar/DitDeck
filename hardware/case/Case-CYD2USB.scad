// Case by IW1RMM (GPL v3). Names translated to English for DitDeck, geometry unchanged.
// Put Case-Front_Panel.stl and Case-Rear_Panel.stl from his repository in a folder named "original".
// Dimensions in mm. Select "front" or "rear".
part = "front"; // [front,rear]

// Coordinates in the original STL assembly.
micro_usb_centre = 16.4;
usb_c_centre = 26.6;
micro_usb_width = 10.5;
usb_c_width = 12.5;
opening_z_min = -4.0;
opening_z_max = 2.3;

// Both plug housings can enter the wall opening.
// The original Micro-USB recess lies between these limits.
module usb_opening() {
    y_min = micro_usb_centre - micro_usb_width / 2;
    y_max = usb_c_centre + usb_c_width / 2;
    translate([86.8, y_min, opening_z_min])
        cube([5, y_max-y_min, opening_z_max-opening_z_min]);
}

module engraving() {
    translate([80, 28, 7-0.4])
        rotate([0, 0, 90])
            linear_extrude(height=0.6)
                text("CW Encoder", size=5.5, font="Liberation Sans:style=Bold",
                     halign="center", valign="center", $fn=32);
}

assert(part == "front" || part == "rear", "Choose front or rear");
difference() {
    if (part == "front")
        import("original/Case-Front_Panel.stl", convexity=10);
    else
        import("original/Case-Rear_Panel.stl", convexity=10);
    usb_opening();
    if (part == "front") engraving();
}
