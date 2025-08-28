# showing_cat_mesh_mic.py
import open3d as o3d
import time
import numpy as np
import pyaudio
import threading


class MusicReactiveCat:
    def __init__(self, mesh_path="cat.glb"):
        self.mesh_path = mesh_path
        self.rotate_speed = 0
        self.running = True
        self.original_vertices = None  # store original position

    def audio_loop(self):
        """Listen to microphone and measure volume (energy)"""
        chunk = 1024
        p = pyaudio.PyAudio()

        # Open microphone stream
        stream = p.open(format=pyaudio.paInt16,
                        channels=1,
                        rate=44100,
                        input=True,
                        frames_per_buffer=chunk)

        while self.running:
            data = stream.read(chunk, exception_on_overflow=False)

            # Convert audio chunk to numpy array
            audio_data = np.frombuffer(data, dtype=np.int16)
            volume = np.linalg.norm(audio_data) / len(audio_data)

            # Debug print to see raw volume
            print("Volume:", volume)

            # Adjusted threshold for mic input
            if volume > 25:  # try lower threshold
                self.rotate_speed = min(volume * 2, 200)  # scale it up
            else:
                self.rotate_speed = 0  # pause when quiet

        stream.stop_stream()
        stream.close()
        p.terminate()

    def show_cat(self):
        # Load mesh
        mesh = o3d.io.read_triangle_mesh(self.mesh_path, enable_post_processing=True)
        if not mesh or mesh.is_empty():
            print("[ERROR] Could not load mesh")
            return

        mesh.compute_vertex_normals()
        self.original_vertices = np.asarray(mesh.vertices).copy()  # save original

        # Start audio capture & analysis
        audio_thread = threading.Thread(target=self.audio_loop, daemon=True)
        audio_thread.start()

        # Open3D visualizer
        vis = o3d.visualization.Visualizer()
        vis.create_window(window_name="Live Mic Reactive Cat")
        vis.add_geometry(mesh)

        while self.running:
            if self.rotate_speed > 0:
                R = mesh.get_rotation_matrix_from_xyz((0, np.deg2rad(self.rotate_speed), 0))
                mesh.rotate(R, center=mesh.get_center())
            else:
                # snap instantly back to original orientation
                mesh.vertices = o3d.utility.Vector3dVector(self.original_vertices)

            vis.update_geometry(mesh)
            vis.poll_events()
            vis.update_renderer()
            time.sleep(0.05)

        vis.destroy_window()


if __name__ == "__main__":
    app = MusicReactiveCat("cat.glb")
    app.show_cat()
