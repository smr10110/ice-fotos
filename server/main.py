import editor
import Ice

with Ice.Communicator(["--Ice.MessageSizeMax=20480"]) as communicator:
    adapter = communicator.createObjectAdapterWithEndpoints("FotosAdapter", "tcp -p 4063")
    adapter.add(editor.EditorFotosI(), Ice.Identity(name="editor"))
    adapter.activate()
    print("Servidor de fotos listo en el puerto 4063...")

    try:
        communicator.waitForShutdown()
    except KeyboardInterrupt:
        print("Cerrando servidor...")
