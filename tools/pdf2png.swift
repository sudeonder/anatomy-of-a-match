import Foundation
import PDFKit
import AppKit
// usage: swift pdf2png.swift in.pdf out_prefix maxpix
let a = CommandLine.arguments
guard a.count >= 4, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { fputs("usage: in.pdf out_prefix maxpix\n", stderr); exit(1) }
let maxpix = CGFloat(Double(a[3]) ?? 2000)
for i in 0..<doc.pageCount {
    guard let page = doc.page(at: i) else { continue }
    let r = page.bounds(for: .mediaBox)
    let s = maxpix / max(r.width, r.height)
    let w = Int(r.width * s), h = Int(r.height * s)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    let ctx = NSGraphicsContext(bitmapImageRep: rep)!
    NSGraphicsContext.current = ctx
    ctx.cgContext.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
    ctx.cgContext.fill(CGRect(x: 0, y: 0, width: w, height: h))
    ctx.cgContext.scaleBy(x: s, y: s)
    page.draw(with: .mediaBox, to: ctx.cgContext)
    ctx.flushGraphics()
    let out = "\(a[2])_p\(i + 1).png"
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: out))
    print("wrote", out, w, h, "pages:", doc.pageCount, "size in:", r.width/72, "x", r.height/72)
}
