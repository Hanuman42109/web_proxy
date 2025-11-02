# 🌐 HTTP Web Proxy Server with Caching

This project implements a small, single-threaded HTTP web proxy server in Python, designed to serve client requests and cache retrieved web objects to improve performance on subsequent requests. The proxy is built using Python's standard `socket` library and fulfills the requirements of the HTTP Web Proxy Server lab assignment.

## ✨ Features and Functionality

| Feature | Description |
| :--- | :--- |
| **Caching Mechanism** | The proxy handles a **Cache Miss** by fetching the full HTTP response from the destination web server (Port 80) and storing it in a local file (`./[hostname]`). |
| **Cache Hit Handling** | Upon a subsequent request for the same resource (**Cache Hit**), the content is served directly from the local cache file, significantly reducing latency. |
| **Robustness & Filtering** | Includes custom logic to filter and ignore extraneous browser traffic (e.g., requests for `favicon.ico`) that would otherwise result in `getaddrinfo failed` errors, ensuring server stability. |
| **Clean Output** | Implements logic to strip duplicate HTTP response headers from cached content, ensuring the web page renders cleanly in the client's browser without displaying header text. |
| **Graceful Shutdown** | Uses socket timeouts (`settimeout`) and a `KeyboardInterrupt` handler to ensure the server stops cleanly and immediately when **Ctrl+C** is pressed, preventing the program from hanging on `accept()`. |

---

## 🚀 How to Run and Test the Proxy Server

### 1. Requirements

* Python 3 (standard installation)

### 2. Execution

The server requires the host machine's IP address (usually `127.0.0.1` for local testing) as a command-line argument. The server listens on **Port 9999**.

1.  Open your command prompt or terminal.
2.  Run the server:

    ```bash
    python ProxyServer.py 127.0.0.1
    ```

3.  The console will display: `Ready to serve...`

### 3. Testing (Direct URL Method)

The proxy is tested using the **Direct URL Method**, where the browser is instructed to use the proxy's address with the destination URL appended as the path.

1.  Open a web browser (e.g., Firefox).
2.  Navigate to the following URL. Using `www.example.org` is recommended to avoid forced HTTPS redirects.

    ```
    [http://127.0.0.1:9999/www.example.org](http://127.0.0.1:9999/www.example.org)
    ```

**Expected Console Output:**

| Step | Expected Log Output | Result |
| :--- | :--- | :--- |
| **1st Request** | Clean logs (Cache Miss) | Page loads successfully; cache file created. |
| **2nd Request** | `Read from cache` (Cache Hit) | Page loads instantly and cleanly from the cache. |
| **Shutdown** | `Shutting down server gracefully...` | Server terminates immediately upon Ctrl+C. |

---