"use client";

import React, { useRef, useState, useEffect } from "react";
import axios from "axios";

interface BackgroundImageUploaderProps {
  imageUrl: string | null;
  onImageChange: (url: string | null, file?: File) => void;
}

const BackgroundImageUploader: React.FC<BackgroundImageUploaderProps> = ({ imageUrl, onImageChange }) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [localPreview, setLocalPreview] = useState<string | null>(imageUrl);
  const [uploading, setUploading] = useState<boolean>(false);

  // Upload to backend when file changes
  useEffect(() => {
    if (!selectedFile) return;
    const uploadImage = async () => {
      setUploading(true);
      try {
        const formData = new FormData();
        formData.append("file", selectedFile);
        const res = await axios.post("http://127.0.0.1:8000/upload-imagekit", formData, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        const url = res.data.url || res.data.image_url || res.data.fileUrl || res.data.file_url; // adapt to your backend response
        if (url) {
          onImageChange(url, selectedFile);
        }
      } catch (err) {
        alert("Image upload failed");
      } finally {
        setUploading(false);
      }
    };
    uploadImage();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedFile]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (!(file.type === "image/jpeg" || file.type === "image/png")) {
        alert("Only JPEG and PNG images are allowed.");
        onImageChange(null);
        setSelectedFile(null);
        setLocalPreview(null);
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        const result = reader.result;
        if (typeof result === "string") {
          setLocalPreview(result);
          setSelectedFile(file);
        } else {
          setLocalPreview(null);
          setSelectedFile(null);
        }
      };
      reader.readAsDataURL(file);
    } else {
      onImageChange(null);
      setSelectedFile(null);
      setLocalPreview(null);
    }
  };

  return (
    <div className="flex flex-col items-center gap-3 p-4 bg-white rounded-xl shadow-md border border-gray-200">
      <label className="font-semibold text-gray-800">Background Image</label>
      {(localPreview || imageUrl) ? (
        <img
          src={localPreview ?? imageUrl ?? undefined}
          alt="Background Preview"
          className="w-96 h-64 object-cover rounded-lg border mb-2"
        />
      ) : (
        <div className="w-96 h-64 flex items-center justify-center bg-gray-100 rounded-lg border text-gray-400 mb-2">
          No image selected
        </div>
      )}
      {uploading && (
        <div className="text-xs text-indigo-500 mt-1">Uploading...</div>
      )}
      <input
        ref={fileInputRef}
        type="file"
        accept="image/jpeg,image/png"
        className="hidden"
        onChange={handleFileChange}
      />
      <button
        type="button"
        className="px-4 py-2 rounded bg-indigo-500 text-white hover:bg-indigo-600 text-sm font-medium"
        onClick={() => fileInputRef.current?.click()}
      >
        {imageUrl ? "Change Image" : "Upload Image"}
      </button>
      {imageUrl && (
        <button
          type="button"
          className="px-3 py-1 rounded bg-gray-200 text-gray-600 hover:bg-gray-300 text-xs mt-1"
          onClick={() => onImageChange(null)}
        >
          Remove Image
        </button>
      )}
    </div>
  );
};

export default BackgroundImageUploader;
