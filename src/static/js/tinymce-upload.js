/**
 * TinyMCE Presigned URL Image Upload Handler
 *
 * Intercepts image uploads from TinyMCE and:
 * 1. Requests a presigned URL from the backend
 * 2. Uploads the image directly to S3/MinIO
 * 3. Confirms upload and returns URL to TinyMCE
 */

function presignedUploadHandler(blobInfo, progress) {
  return new Promise((resolve, reject) => {
    const filename = blobInfo.filename();
    const ext = filename.split(".").pop().toLowerCase() || "jpg";
    const csrfToken = getCsrfToken();

    // Step 1: Request presigned URL
    fetch("/api/media/presign/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": csrfToken,
      },
      credentials: "include",
      body: JSON.stringify({ extension: ext, category: "notice" }),
    })
      .then((response) => {
        if (!response.ok) throw new Error("Failed to get presigned URL");
        return response.json();
      })
      .then((data) => {
        const { upload_url, asset_id } = data;

        // Step 2: Upload directly to S3
        const xhr = new XMLHttpRequest();
        xhr.open("PUT", upload_url, true);
        xhr.setRequestHeader("Content-Type", blobInfo.blob().type);

        xhr.upload.onprogress = (e) => {
          if (e.lengthComputable) {
            progress((e.loaded / e.total) * 100);
          }
        };

        xhr.onload = () => {
          if (xhr.status === 200) {
            // Step 3: Confirm upload and get URL
            fetch(`/api/media/upload-complete/${asset_id}/`, {
              method: "POST",
              headers: { "X-CSRFToken": csrfToken },
              credentials: "include",
            })
              .then((response) => {
                if (!response.ok) throw new Error("Upload confirmation failed");
                return response.json();
              })
              .then((result) => resolve(result.url))
              .catch((error) => reject(error.message));
          } else {
            reject("Image upload failed: " + xhr.status);
          }
        };

        xhr.onerror = () => reject("Image upload failed");
        xhr.send(blobInfo.blob());
      })
      .catch((error) => reject(error.message || "Image upload failed"));
  });
}

function getCsrfToken() {
  const cookies = document.cookie.split(";");
  for (let cookie of cookies) {
    const [name, value] = cookie.trim().split("=");
    if (name === "csrftoken") return value;
  }
  return "";
}
