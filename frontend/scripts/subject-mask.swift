// Finds the people or buildings standing in front in each picture, with the
// detector built into macOS 14 and later. Used by make-depth.mjs.
//   swift subject-mask.swift <list file: "input<TAB>output.png" per line>
import CoreImage
import Foundation
import ImageIO
import Vision

let context = CIContext()
let gray = CGColorSpace(name: CGColorSpace.linearGray)!

for line in try String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8).split(separator: "\n") {
  autoreleasepool {
    let pair = line.split(separator: "\t").map(String.init)
    guard let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: pair[0]) as CFURL, nil),
      let picture = CGImageSourceCreateImageAtIndex(source, 0, nil)
    else { return print("unreadable\t\(pair[0])") }
    let handler = VNImageRequestHandler(cgImage: picture)
    let request = VNGenerateForegroundInstanceMaskRequest()
    do {
      try handler.perform([request])
      guard let found = request.results?.first else { return print("none\t\(pair[0])") }
      let mask = try found.generateScaledMaskForImage(forInstances: found.allInstances, from: handler)
      try context.writePNGRepresentation(of: CIImage(cvPixelBuffer: mask), to: URL(fileURLWithPath: pair[1]), format: .L8, colorSpace: gray)
      print("found\t\(pair[0])")
    } catch { print("failed\t\(pair[0])\t\(error.localizedDescription)") }
  }
}
