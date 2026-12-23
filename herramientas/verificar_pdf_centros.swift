// Control local en macOS. Ejecutar desde la raíz del repositorio después de generar la galería.
import Foundation
import PDFKit

func errorDeRevision(_ mensaje: String) -> Never {
    FileHandle.standardError.write(Data("Error en los PDF de Centros. \(mensaje)\n".utf8))
    exit(1)
}

let indice = URL(fileURLWithPath: "centros/index.html")
let html = try String(contentsOf: indice, encoding: .utf8)
let patron = try NSRegularExpression(pattern: #"href="(\.\./docs/(?:afiches|capacitacion)/[^"]+\.pdf)""#)
let enlaces = patron.matches(in: html, range: NSRange(html.startIndex..., in: html)).map {
    (html as NSString).substring(with: $0.range(at: 1))
}
let afiches = enlaces.filter { $0.hasPrefix("../docs/afiches/") }
guard afiches.count == 8, enlaces.count == 9, Set(enlaces).count == 9 else {
    errorDeRevision("Se esperaban ocho afiches distintos y una guía en centros/index.html.")
}

for enlace in enlaces {
    let ruta = indice.deletingLastPathComponent().appendingPathComponent(enlace).standardizedFileURL
    let nombre = ruta.lastPathComponent
    let guia = !afiches.contains(enlace)
    guard let pdf = PDFDocument(url: ruta), !pdf.isLocked, pdf.pageCount == (guia ? 2 : 1) else {
        errorDeRevision("Revise el archivo, su acceso y el número de páginas de \(nombre).")
    }
    var destinos = Set<String>()
    for numero in 0..<pdf.pageCount {
        guard let pagina = pdf.page(at: numero) else { errorDeRevision("Página ilegible en \(nombre).") }
        let hoja = pagina.bounds(for: .mediaBox)
        guard abs(hoja.width - 595.28) < 2, abs(hoja.height - 841.89) < 2,
              let texto = pagina.string, !texto.isEmpty else {
            errorDeRevision("Revise el formato A4 y el texto de \(nombre), página \(numero + 1).")
        }
        for anotacion in pagina.annotations {
            if let accion = anotacion.action as? PDFActionURL, let url = accion.url {
                destinos.insert(url.absoluteString)
            }
        }
    }
    if guia {
        for destino in ["https://console.groq.com/keys", "https://centros-empresariales-ellucian.vercel.app/centros/"] {
            guard destinos.contains(destino) else { errorDeRevision("Falta el enlace a \(destino) en la guía.") }
        }
    }
    print("OK · \(nombre)")
}
print("8 afiches y 1 guía verificados en A4.")
