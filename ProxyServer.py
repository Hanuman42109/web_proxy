from socket import *
import sys
# Import timeout explicitly from socket module for clarity
from socket import timeout 

if len(sys.argv) <= 1:
    print('Usage "python ProxyServer.py server_ip"\n[server_ip It is the IP Address Of Proxy Server')
    sys.exit(2)

# Create a server socket, bind it to a port and start listening
tcpSerSock = socket(AF_INET, SOCK_STREAM)

# Fill in start. (Bind and Listen)
server_ip = sys.argv[1]
serverPort = 9999
tcpSerSock.bind((server_ip, serverPort))
tcpSerSock.listen(5)
# Fill in end.

# Set a timeout on the listening socket to prevent infinite blocking on accept()
tcpSerSock.settimeout(2.0) 

# Wrap the main loop in a try/except block to catch Ctrl+C
try: 
    while 1:
        # Strat receiving data from the client
        print('Ready to serve...')
        
        # Wrap accept() in a try/except to handle the timeout error
        try:
            tcpCliSock, addr = tcpSerSock.accept()
        except timeout:
            # If a timeout occurs, just skip to the start of the loop (allowing Ctrl+C to check)
            continue
            
        print('Received a connection from:', addr)
        
        # Fill in start. (Receive message from client)
        message = tcpCliSock.recv(4096).decode()
        # Fill in end.

        # **STEP 1: Check for Empty or Malformed Request Line**
        if len(message) < 1: 
            tcpCliSock.close()
            continue 
        
        # Extract the filename (URL) from the given message
        try:
            # message.split()[1] gets the path, e.g., '/www.google.com'
            url_path = message.split()[1]
            
            # Strip the leading slash to get the hostname/path, e.g., 'www.google.com' or 'favicon.ico'
            filename = url_path.strip('/') 
            
            # **Robustness Check: Only process requests that look like a top-level domain**
            if not (filename.startswith('www.') or '.com' in filename or '.org' in filename):
                raise ValueError("Not a valid top-level domain request.")

            # If it passes the check, proceed with the original logic:
            hostn = filename.replace("www.", "", 1)
            
        except (IndexError, ValueError) as e:
            print(f"Skipping ancillary request or bad format: {e}")
            tcpCliSock.close()
            continue
            
        fileExist = "false"
        filetouse = "/" + filename 

        try:
            # Check whether the file exists in the cache
            f = open(filetouse[1:], "r")
            outputdata = f.readlines()
            f.close()
            fileExist = "true"
            
            # Find the end of the cached headers (where the body starts)
            body_start_index = 0
            for i, line in enumerate(outputdata):
                if line == '\r\n' or line == '\n':
                    body_start_index = i + 1
                    break
            
            # ProxyServer finds a cache hit and generates its own minimal response headers
            tcpCliSock.send("HTTP/1.0 200 OK\r\n".encode())
            tcpCliSock.send("Content-Type: text/html\r\n\r\n".encode()) 
            
            # Fill in start. (Send ONLY the body content from cache to client)
            for line in outputdata[body_start_index:]: 
                tcpCliSock.send(line.encode())
            # Fill in end.
            
            print('Read from cache')

        # Error handling for file not found in cache
        except IOError:
            if fileExist == "false":
                # Create a socket on the proxyserver
                # Fill in start. (Create a new socket for connecting to the web server)
                c = socket(AF_INET, SOCK_STREAM)
                # Fill in end.
                
                hostn = filename.replace("www.", "", 1)
                
                try:
                    # Connect to the socket to port 80
                    # Fill in start. (Connect to the web server)
                    c.connect((hostn, 80))
                    # Fill in end.
                    
                    # Construct the request to be sent to the web server
                    request = "GET / HTTP/1.0\r\nHost: " + filename + "\r\n\r\n"
                    c.sendall(request.encode())

                    # Read the response into buffer (read until socket closes or an error)
                    buffer = b""
                    while True:
                        data = c.recv(4096)
                        if not data:
                            break
                        buffer += data
                    
                    # Create a new file in the cache for the requested file.
                    tmpFile = open("./" + filename, "wb")
                    
                    # Fill in start. (Send response to client and cache it)
                    tcpCliSock.sendall(buffer)
                    tmpFile.write(buffer)
                    tmpFile.close()
                    # Fill in end.
                    
                except Exception as e:
                    print(f"Illegal request due to error: {e}")
                    
                finally:
                    c.close() # Close the socket to the web server
                    
            else:
                # HTTP response message for file not found
                # Fill in start. (404 Not Found response)
                tcpCliSock.send("HTTP/1.0 404 Not Found\r\n\r\n".encode())
                tcpCliSock.send("<html><body><h1>404 Not Found</h1></body></html>\r\n".encode())
                # Fill in end.
                
        # Close the client socket
        tcpCliSock.close()

# Catch the KeyboardInterrupt (Ctrl+C) outside the loop
except KeyboardInterrupt:
    print("\nShutting down server gracefully...")
    tcpSerSock.close()
    sys.exit()