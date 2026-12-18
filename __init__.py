def classFactory(iface):
    from .plugin import CrsImportPlugin

    return CrsImportPlugin(iface)
