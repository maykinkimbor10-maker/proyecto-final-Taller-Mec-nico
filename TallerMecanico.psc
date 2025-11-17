Algoritmo TallerMecanico
	
	Definir MAX Como Entero
	Definir clienteNombre, clienteTelefono, vehiculoMarca, vehiculoMatricula, ordenFecha, ordenEstado Como Caracter
	Definir vehiculoClienteID, ordenVehiculoID, ordenClienteID, clienteCount, vehiculoCount, ordenCount, opcion Como Entero
	Definir ordenTotal Como Real
	
	MAX <- 200
	
	Dimension clienteNombre[MAX]
	Dimension clienteTelefono[MAX]
	Dimension vehiculoClienteID[MAX]
	Dimension vehiculoMarca[MAX]
	Dimension vehiculoMatricula[MAX]
	Dimension ordenVehiculoID[MAX]
	Dimension ordenClienteID[MAX]
	Dimension ordenFecha[MAX]
	Dimension ordenEstado[MAX]
	Dimension ordenTotal[MAX]
	
	clienteCount <- 0
	vehiculoCount <- 0
	ordenCount <- 0
	
	Repetir
		Escribir ""
		Escribir "--- Menu Taller Mecanico ---"
		Escribir "1. Registrar cliente"
		Escribir "2. Listar clientes"
		Escribir "3. Registrar vehiculo"
		Escribir "4. Listar vehiculos"
		Escribir "5. Crear orden de servicio"
		Escribir "6. Listar ordenes"
		Escribir "7. Cambiar estado de orden"
		Escribir "8. Facturar orden"
		Escribir "9. Salir"
		Escribir "Opcion: "
		Leer opcion
		
		Si opcion = 1 Entonces
			AgregarCliente(clienteNombre, clienteTelefono, clienteCount, MAX)
		SiNo 
			Si opcion = 2 Entonces
				ListarClientes(clienteNombre, clienteTelefono, clienteCount)
			SiNo 
				Si opcion = 3 Entonces
					AgregarVehiculo(vehiculoClienteID, vehiculoMarca, vehiculoMatricula, vehiculoCount, clienteCount, MAX)
				SiNo 
					Si opcion = 4 Entonces
						ListarVehiculos(vehiculoClienteID, vehiculoMarca, vehiculoMatricula, vehiculoCount)
					SiNo 
						Si opcion = 5 Entonces
							CrearOrden(ordenVehiculoID, ordenClienteID, ordenFecha, ordenEstado, ordenTotal, ordenCount, vehiculoCount, vehiculoClienteID)
						SiNo 
							Si opcion = 6 Entonces
								ListarOrdenes(ordenVehiculoID, ordenClienteID, ordenFecha, ordenEstado, ordenTotal, ordenCount)
							SiNo 
								Si opcion = 7 Entonces
									CambiarEstadoOrden(ordenEstado, ordenCount)
								SiNo 
									Si opcion = 8 Entonces
										FacturarOrden(ordenEstado, ordenTotal, ordenCount)
									SiNo 
										Si opcion = 9 Entonces
											Escribir "Saliendo..."
										SiNo
											Escribir "Opcion invalida"
										FinSi
									FinSi
								FinSi
							FinSi
						FinSi
					FinSi
				FinSi
			FinSi
		FinSi
		
	Hasta Que opcion = 9
	
FinAlgoritmo

SubProceso AgregarCliente(cNombre, cTelefono, cCount, maximo)
	Si cCount < maximo Entonces
		cCount <- cCount + 1
		Escribir "Nombre: "
		Leer cNombre[cCount]
		Escribir "Telefono: "
		Leer cTelefono[cCount]
		Escribir "Cliente ID: ", cCount
	SiNo
		Escribir "Error: Maximo de clientes alcanzado."
	FinSi
FinSubproceso

SubProceso ListarClientes(cNombre, cTelefono, cCount)
	Si cCount = 0 Entonces
		Escribir "No hay clientes registrados."
	SiNo
		Para i <- 1 Hasta cCount Con Paso 1 Hacer
			Escribir i, " - ", cNombre[i], " - ", cTelefono[i]
		FinPara
	FinSi
FinSubproceso

SubProceso AgregarVehiculo(vClienteID, vMarca, vMatricula, vCount, cCount, maximo)
	Definir idValido Como Logico
	Definir idIngresado Como Entero
	
	Si cCount = 0 Entonces
		Escribir "No hay clientes registrados. Agregue un cliente primero."
	SiNo
		Si vCount < maximo Entonces
			idValido <- Falso
			Mientras No idValido Hacer
				Escribir "ID cliente: "
				Leer idIngresado
				Si idIngresado >= 1 Y idIngresado <= cCount Entonces
					idValido <- Verdadero
				SiNo
					Escribir "ID de cliente invalido. Intente de nuevo."
				FinSi
			FinMientras
			vCount <- vCount + 1
			vClienteID[vCount] <- idIngresado
			Escribir "Marca: "
			Leer vMarca[vCount]
			Escribir "Matricula: "
			Leer vMatricula[vCount]
			Escribir "Vehiculo ID: ", vCount
		SiNo
			Escribir "Error: Maximo de vehiculos alcanzado."
		FinSi
	FinSi
FinSubproceso

SubProceso ListarVehiculos(vClienteID, vMarca, vMatricula, vCount)
	Si vCount = 0 Entonces
		Escribir "No hay vehiculos registrados."
	SiNo
		Para i <- 1 Hasta vCount Con Paso 1 Hacer
			Escribir i, " - Cliente ID: ", vClienteID[i], " - Marca: ", vMarca[i], " - Matricula: ", vMatricula[i]
		FinPara
	FinSi
FinSubproceso

SubProceso CrearOrden(oVehiculoID, oClienteID, oFecha, oEstado, oTotal, oCount, vCount, vClienteID)
	Definir idValido Como Logico
	Definir idIngresado Como Entero
	
	Si vCount = 0 Entonces
		Escribir "No hay vehiculos registrados. Agregue un vehiculo primero."
	SiNo
		Si oCount < MAX Entonces
			idValido <- Falso
			Mientras No idValido Hacer
				Escribir "ID vehiculo: "
				Leer idIngresado
				Si idIngresado >= 1 Y idIngresado <= vCount Entonces
					idValido <- Verdadero
				SiNo
					Escribir "ID de vehiculo invalido. Intente de nuevo."
				FinSi
			FinMientras
			oCount <- oCount + 1
			oVehiculoID[oCount] <- idIngresado
			oClienteID[oCount] <- vClienteID[oVehiculoID[oCount]]
			
			Escribir "Fecha: "
			Leer oFecha[oCount]
			oEstado[oCount] <- "Pendiente"
			
			Definir manoObra, partes Como Real
			Escribir "Costo mano de obra: "
			Leer manoObra
			Escribir "Subtotal partes: "
			Leer partes
			oTotal[oCount] <- manoObra + partes
			
			Escribir "Orden ID: ", oCount
		SiNo
			Escribir "Error: Maximo de ordenes alcanzado."
		FinSi
	FinSi
FinSubproceso

SubProceso ListarOrdenes(oVehiculoID, oClienteID, oFecha, oEstado, oTotal, oCount)
	Si oCount = 0 Entonces
		Escribir "No hay ordenes registradas."
	SiNo
		Para i <- 1 Hasta oCount Con Paso 1 Hacer
			Escribir i, " - Vehiculo ID: ", oVehiculoID[i], " - Cliente ID: ", oClienteID[i], " - Fecha: ", oFecha[i], " - Estado: ", oEstado[i], " - Total: ", oTotal[i]
		FinPara
	FinSi
FinSubproceso

SubProceso CambiarEstadoOrden(oEstado, oCount)
	Definir idValido Como Logico
	Definir idIngresado Como Entero
	
	Si oCount = 0 Entonces
		Escribir "No hay ordenes registradas para cambiar su estado."
	SiNo
		idValido <- Falso
		Mientras No idValido Hacer
			Escribir "ID de la orden a modificar: "
			Leer idIngresado
			Si idIngresado >= 1 Y idIngresado <= oCount Entonces
				idValido <- Verdadero
			SiNo
				Escribir "ID de orden invalido. Intente de nuevo."
			FinSi
		FinMientras
		
		Escribir "Estado actual: ", oEstado[idIngresado]
		Escribir "Nuevo estado: "
		Leer oEstado[idIngresado]
		Escribir "Estado de la orden ", idIngresado, " actualizado."
	FinSi
FinSubproceso

SubProceso FacturarOrden(oEstado, oTotal, oCount)
	Definir idValido Como Logico
	Definir idIngresado Como Entero
	
	Si oCount = 0 Entonces
		Escribir "No hay ordenes registradas para facturar."
	SiNo
		idValido <- Falso
		Mientras No idValido Hacer
			Escribir "ID de la orden a facturar: "
			Leer idIngresado
			Si idIngresado >= 1 Y idIngresado <= oCount Entonces
				idValido <- Verdadero
			SiNo
				Escribir "ID de orden invalido. Intente de nuevo."
			FinSi
		FinMientras
		
		Si oEstado[idIngresado] = "Finalizada" Entonces
			Definir pago Como Caracter
			Escribir "Total a pagar: ", oTotal[idIngresado]
			Escribir "Forma de pago: "
			Leer pago
			Escribir "Factura de la orden ", idIngresado, " generada exitosamente."
		SiNo
			Escribir "La orden ", idIngresado, " no esta finalizada. No se puede facturar."
		FinSi
	FinSi
FinSubproceso