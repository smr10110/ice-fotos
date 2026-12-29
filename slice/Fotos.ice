module Fotos
{
    sequence<byte> Imagen;

    interface EditorFotos
    {
        Imagen desenfocar(Imagen foto, int intensidad);
        Imagen marcadeagua(Imagen foto, string texto);
    }
}