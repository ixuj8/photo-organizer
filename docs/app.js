const API_URL = "https://9qzrsbakvh.execute-api.us-east-2.amazonaws.com";

const form = document.querySelector("#upload-form");
const button = document.querySelector("#upload-button");
const message = document.querySelector("#message");
const gallery = document.querySelector("#gallery");

async function getPhotos() {
  const response = await fetch(`${API_URL}/photos`);
  if (!response.ok) throw new Error("Couldn't load the photos");
  const data = await response.json();
  return data.photos;
}

function showPhotos(photos) {
  gallery.replaceChildren();
  for (const photo of photos) {
    const image = document.createElement("img");
    image.src = photo.thumbnail_url;
    image.alt = photo.name;

    const caption = document.createElement("figcaption");
    const date = photo.taken_at ?? "Date unknown";
    caption.textContent = `${photo.width} × ${photo.height}, ${date}`;

    const figure = document.createElement("figure");
    figure.append(image, caption);
    gallery.append(figure);
  }
}

async function uploadPhoto(file, code) {
  const response = await fetch(`${API_URL}/uploads`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-upload-code": code },
    body: JSON.stringify({ content_type: file.type }),
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);

  const body = new FormData();
  for (const [name, value] of Object.entries(data.upload.fields)) {
    body.append(name, value);
  }
  body.append("file", file);

  const result = await fetch(data.upload.url, { method: "POST", body });
  if (!result.ok) throw new Error("S3 refused the photo. Is it over 10 MB?");
  return data.upload.fields.key;
}

async function waitForPhoto(name) {
  for (let attempt = 0; attempt < 10; attempt++) {
    const photos = await getPhotos();
    if (photos.some((photo) => photo.name === name)) return photos;
    await new Promise((resolve) => setTimeout(resolve, 1500));
  }
  throw new Error("The thumbnail is taking a while. Try refreshing.");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const file = document.querySelector("#photo").files[0];
  const code = document.querySelector("#code").value;
  button.disabled = true;

  try {
    message.textContent = "Uploading...";
    const name = await uploadPhoto(file, code);
    message.textContent = "Making a thumbnail...";
    showPhotos(await waitForPhoto(name));
    message.textContent = "Done!";
  } catch (error) {
    message.textContent = error.message;
  } finally {
    button.disabled = false;
  }
});

getPhotos()
  .then((photos) => {
    showPhotos(photos);
    if (photos.length === 0) message.textContent = "No photos yet";
  })
  .catch((error) => {
    message.textContent = error.message;
  });
