frappe.pages['face-attendance'].on_page_load = function (wrapper) {
	let page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Face Attendance',
		single_column: true
	});

	let $container = $(wrapper).find('.layout-main-section');
	$container.html(`
		<div style="text-align:center">
			<video id="video" width="640" height="480" autoplay></video><br>
			<button id="capture" class="btn btn-primary">Mark Attendance</button>
			<canvas id="canvas" width="640" height="480" style="display:none;"></canvas>
			<p id="result" style="margin-top: 10px; font-weight: bold;"></p>
		</div>
	`);

	let video = document.getElementById('video');
	let canvas = document.getElementById('canvas');
	let result = document.getElementById('result');

	navigator.mediaDevices.getUserMedia({ video: true })
		.then((stream) => {
			video.srcObject = stream;
		})
		.catch((err) => {
			console.error("Camera error:", err);
			result.innerText = "Camera access denied!";
		});

	document.getElementById('capture').addEventListener('click', () => {
		let context = canvas.getContext('2d');
		context.drawImage(video, 0, 0, canvas.width, canvas.height);
		let dataURL = canvas.toDataURL('image/jpeg');

		frappe.call({
			method: 'test_app.api.face_attendance.face_match',
			args: { image: dataURL },
			callback: function (r) {
				if (r.message) {
					if (r.message.success) {
						result.innerText = `Attendance marked for ${r.message.employee_name}`;
					} else {
						result.innerText = r.message.message;
					}
				} else {
					result.innerText = "API call failed";
				}
			}
		});
	});
};
