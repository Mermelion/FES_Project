#########################
##     MAIN : HAR      ##
#########################

# Punt d'entrada principal de l'aplicació HAR.
# Crea la finestra gràfica i inicia el bucle d'esdeveniments de Tkinter.

from gui import FinestraPrincipalGUI


def main():
    app = FinestraPrincipalGUI()
    app.mainloop()


if __name__ == "__main__":
    main()