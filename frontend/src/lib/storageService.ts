import { BlobServiceClient } from '@azure/storage-blob';

// Azure Storage configuration
const AZURE_STORAGE_ACCOUNT_NAME = process.env.REACT_APP_AZURE_STORAGE_ACCOUNT_NAME || 'autonerd';
const AZURE_STORAGE_SAS_TOKEN = process.env.REACT_APP_AZURE_STORAGE_SAS_TOKEN;

export class StorageService {
  private config: { accountName: string; sasToken: string | undefined };
  private blobServiceClient: BlobServiceClient | null;

  constructor() {
    this.config = {
      accountName: AZURE_STORAGE_ACCOUNT_NAME,
      sasToken: AZURE_STORAGE_SAS_TOKEN
    };
    this.blobServiceClient = null;
  }

  getBlobServiceClient(): BlobServiceClient {
    if (!this.blobServiceClient) {
      this.blobServiceClient = new BlobServiceClient(
        `https://${AZURE_STORAGE_ACCOUNT_NAME}.blob.core.windows.net/?${AZURE_STORAGE_SAS_TOKEN}`
      );
    }
    return this.blobServiceClient;
  }

  private cleanUrl(url: string): string {
    // Remove query parameters, keeping only the URL up to the file extension
    const urlWithoutQuery = url.split('?')[0];
    return urlWithoutQuery;
  }

  async uploadFile(file: File, userId: string): Promise<string> {
    if (!userId) {
      throw new Error('User ID is required for uploading files');
    }

    if (!file) {
      throw new Error('File is required for upload');
    }

    if (!AZURE_STORAGE_SAS_TOKEN) {
      throw new Error('Azure Storage SAS token is not configured');
    }

    try {
      // Create a unique container name for each user
      const containerName = `user-${userId}`.toLowerCase();
      
      // Get the blob service client
      const blobServiceClient = this.getBlobServiceClient();

      // Get container client
      const containerClient = blobServiceClient.getContainerClient(containerName);

      // Check if container exists, if not create it
      const containerExists = await containerClient.exists();
      if (!containerExists) {
        await containerClient.create({
          access: 'blob' // Allow public read access to blobs
        });
      }

      // Generate unique blob name
      const timestamp = new Date().getTime();
      const randomString = Math.random().toString(36).substring(2, 15);
      const safeFileName = file.name.replace(/[^a-zA-Z0-9.-]/g, '_');
      const uniqueBlobName = `${timestamp}-${randomString}-${safeFileName}`;
      
      // Get block blob client
      const blockBlobClient = containerClient.getBlockBlobClient(uniqueBlobName);

      // Upload the file
      const uploadOptions = {
        blockSize: 4 * 1024 * 1024, // 4MB block size
        concurrency: 20, // 20 concurrent uploads
        blobHTTPHeaders: {
          blobContentType: file.type || 'application/octet-stream'
        }
      };

      // Upload file
      await blockBlobClient.uploadBrowserData(file, uploadOptions);

      // Return the clean public URL (without query parameters)
      return this.cleanUrl(blockBlobClient.url);
    } catch (error) {
      console.error('Error uploading file to Azure Blob Storage:', error);
      // Check if it's a container-related error
      if (error instanceof Error && error.message?.includes('ContainerAlreadyExists')) {
        // If container exists, try uploading again without container creation
        try {
          const containerName = `user-${userId}`.toLowerCase();
          const containerClient = this.getBlobServiceClient().getContainerClient(containerName);
          
          const timestamp = new Date().getTime();
          const randomString = Math.random().toString(36).substring(2, 15);
          const safeFileName = file.name.replace(/[^a-zA-Z0-9.-]/g, '_');
          const uniqueBlobName = `${timestamp}-${randomString}-${safeFileName}`;
          
          const blockBlobClient = containerClient.getBlockBlobClient(uniqueBlobName);
          
          await blockBlobClient.uploadBrowserData(file, {
            blockSize: 4 * 1024 * 1024,
            concurrency: 20,
            blobHTTPHeaders: {
              blobContentType: file.type || 'application/octet-stream'
            }
          });
          
          // Return the clean public URL (without query parameters)
          return this.cleanUrl(blockBlobClient.url);
        } catch (retryError) {
          const errorMessage = retryError instanceof Error ? retryError.message : 'Unknown error';
          throw new Error(`Failed to upload file after container retry: ${errorMessage}`);
        }
      }
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      throw new Error(`Failed to upload file: ${errorMessage}`);
    }
  }
}

export const storageService = new StorageService(); 