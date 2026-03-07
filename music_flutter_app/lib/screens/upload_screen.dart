import 'package:flutter/material.dart';
import 'package:file_picker/file_picker.dart';
import 'package:dio/dio.dart';
import '../config/app_config.dart';
import '../services/auth_service.dart';

class UploadScreen extends StatefulWidget {
  const UploadScreen({super.key});

  @override
  State<UploadScreen> createState() => _UploadScreenState();
}

class _UploadScreenState extends State<UploadScreen> {
  final _formKey = GlobalKey<FormState>();
  final _titleController = TextEditingController();
  final _artistController = TextEditingController();
  final _albumController = TextEditingController();

  PlatformFile? _selectedFile;
  bool _isUploading = false;
  double _uploadProgress = 0.0;
  String? _error;
  bool _isMyRecording = true; // Default to Sury's Recordings

  @override
  void dispose() {
    _titleController.dispose();
    _artistController.dispose();
    _albumController.dispose();
    super.dispose();
  }

  Future<void> _pickFile() async {
    try {
      FilePickerResult? result = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['mp3', 'wav', 'flac', 'm4a', 'aac', 'ogg'],
        allowMultiple: false,
        withData: true, // Important for web
      );

      if (result != null && result.files.isNotEmpty) {
        setState(() {
          _selectedFile = result.files.first;
          _error = null;
        });
      }
    } catch (e) {
      setState(() {
        _error = 'Failed to pick file: ${e.toString()}';
      });
    }
  }

  Future<void> _uploadSong() async {
    if (!_formKey.currentState!.validate() || _selectedFile == null) {
      setState(() {
        _error = 'Please select a file and fill all required fields';
      });
      return;
    }

    setState(() {
      _isUploading = true;
      _uploadProgress = 0.0;
      _error = null;
    });

    try {
      final authService = AuthService();
      final token = await authService.getAccessToken();

      if (token == null) {
        throw Exception('Not authenticated');
      }

      // Prepare file data
      MultipartFile multipartFile;
      
      if (_selectedFile!.bytes != null) {
        // Web: use bytes
        multipartFile = MultipartFile.fromBytes(
          _selectedFile!.bytes!,
          filename: _selectedFile!.name,
        );
      } else if (_selectedFile!.path != null) {
        // Mobile: use file path
        multipartFile = await MultipartFile.fromFile(
          _selectedFile!.path!,
          filename: _selectedFile!.name,
        );
      } else {
        throw Exception('Could not read file data');
      }

      // Use Dio for progress tracking
      final dio = Dio();
      final formData = FormData.fromMap({
        'title': _titleController.text.trim(),
        'artist': _artistController.text.trim(),
        if (_albumController.text.isNotEmpty)
          'album': _albumController.text.trim(),
        'is_my_recording': _isMyRecording.toString(),
        'file': multipartFile,
      });

      final response = await dio.post(
        '${AppConfig.apiBaseUrl}/admin/upload',
        data: formData,
        options: Options(
          headers: {
            'Authorization': 'Bearer $token',
          },
          validateStatus: (status) => status! < 500, // Don't throw on 4xx errors
        ),
        onSendProgress: (sent, total) {
          setState(() {
            _uploadProgress = sent / total;
          });
        },
      );

      if (response.statusCode == 200) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Song uploaded successfully!'),
              backgroundColor: Colors.green,
            ),
          );
          Navigator.of(context).pop(true);
        }
      } else {
        final errorMsg = response.data is Map 
            ? (response.data['detail'] ?? 'Upload failed')
            : 'Upload failed: ${response.statusCode}';
        throw Exception(errorMsg);
      }
    } on DioException catch (e) {
      String errorMsg = 'Upload failed';
      if (e.response != null) {
        errorMsg = e.response!.data is Map
            ? (e.response!.data['detail'] ?? 'Server error')
            : 'Server error: ${e.response!.statusCode}';
      } else if (e.type == DioExceptionType.connectionTimeout) {
        errorMsg = 'Connection timeout - check your internet';
      } else if (e.type == DioExceptionType.receiveTimeout) {
        errorMsg = 'Upload timeout - file might be too large';
      } else {
        errorMsg = 'Network error: ${e.message}';
      }
      
      setState(() {
        _error = errorMsg;
        _isUploading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString().replaceAll('Exception: ', '');
        _isUploading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Upload Song'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Card(
                child: ListTile(
                  leading: const Icon(Icons.audio_file),
                  title: Text(
                    _selectedFile?.name ?? 'No file selected',
                    style: TextStyle(
                      color: _selectedFile == null ? Colors.grey : null,
                    ),
                  ),
                  subtitle: _selectedFile != null
                      ? Text(
                          '${(_selectedFile!.size / 1024 / 1024).toStringAsFixed(2)} MB')
                      : null,
                  trailing: ElevatedButton.icon(
                    onPressed: _isUploading ? null : _pickFile,
                    icon: const Icon(Icons.folder_open),
                    label: const Text('Select File'),
                  ),
                ),
              ),
              const SizedBox(height: 24),
              TextFormField(
                controller: _titleController,
                decoration: const InputDecoration(
                  labelText: 'Song Title *',
                  border: OutlineInputBorder(),
                  prefixIcon: Icon(Icons.music_note),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Please enter song title';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),
              TextFormField(
                controller: _artistController,
                decoration: const InputDecoration(
                  labelText: 'Artist *',
                  border: OutlineInputBorder(),
                  prefixIcon: Icon(Icons.person),
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Please enter artist name';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),
              TextFormField(
                controller: _albumController,
                decoration: const InputDecoration(
                  labelText: 'Album (Optional)',
                  border: OutlineInputBorder(),
                  prefixIcon: Icon(Icons.album),
                ),
              ),
              const SizedBox(height: 24),
              Card(
                child: SwitchListTile(
                  title: const Text('Add to Sury\'s Recordings'),
                  subtitle: Text(
                    _isMyRecording
                        ? 'This is your original recording'
                        : 'This is a cover/other song',
                  ),
                  value: _isMyRecording,
                  onChanged: (value) {
                    setState(() {
                      _isMyRecording = value;
                    });
                  },
                ),
              ),
              const SizedBox(height: 24),
              if (_error != null)
                Padding(
                  padding: const EdgeInsets.only(bottom: 16),
                  child: Text(
                    _error!,
                    style: const TextStyle(color: Colors.red),
                    textAlign: TextAlign.center,
                  ),
                ),
              if (_isUploading)
                Column(
                  children: [
                    LinearProgressIndicator(
                      value: _uploadProgress,
                      minHeight: 8,
                    ),
                    const SizedBox(height: 8),
                    Text(
                      '${(_uploadProgress * 100).toStringAsFixed(0)}% uploaded',
                      style: Theme.of(context).textTheme.bodyLarge,
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      'Processing audio...',
                      style: TextStyle(color: Colors.grey),
                    ),
                  ],
                )
              else
                ElevatedButton.icon(
                  onPressed: _uploadSong,
                  icon: const Icon(Icons.upload),
                  label: const Text('Upload Song'),
                  style: ElevatedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(vertical: 16),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }
}
